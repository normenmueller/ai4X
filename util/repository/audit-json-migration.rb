# Compare the JSON migration with the exact source objects in a pre-migration tree.
require_relative 'pinned-data'
require 'open3'

module Migration
  def self.schema(field)
    result = field.reject { |key, _| key == 'required' }
    if field['properties']
      properties = field['properties']
      result['additionalProperties'] = false
      result['required'] = properties.keys.select { |key| properties[key]['required'] }
      result['properties'] = properties.transform_values { |value| schema(value) }
    end
    result['items'] = schema(field['items']) if field['items']
    result
  end

  def self.expected(path, bytes)
    data = PinnedData.mapping(PinnedData.legacy_json(bytes))
    return data unless path.end_with?('capability-meta.schema.yaml')

    # Translate draft field flags into JSON Schema keywords. Keep descriptions
    # and version, and distinguish structural verification from release adoption.
    fields = data.fetch('fields')
    fields['source_scope'] = {'type' => 'string', 'pattern' => '\S',
                              'description' => 'Scope of the cited evidence for this capability.'}
    schema('type' => 'object', 'properties' => fields).merge(
      '$schema' => 'https://json-schema.org/draft/2020-12/schema',
      'title' => 'Capability metadata proposal ' + data.fetch('schema').fetch('version'),
      '$comment' => 'Draft for review. A release owner must separately select the release schema.'
    )
  end

  def self.compare(revision)
    tree = IO.popen(['git', 'ls-tree', '-r', '-z', revision, '--', '.ai4x', 'src/res/corpus'], &:read)
    raise 'Cannot read baseline tree' unless $?.success?
    files = tree.split("\0").select { |entry| entry.end_with?('.yaml') }
    raise 'No migration inputs found' if files.empty?
    Open3.popen2('git', 'cat-file', '--batch') do |input, output, process|
      files.each do |entry|
        attrs, path = entry.split("\t", 2)
        input.puts attrs.split.last
        input.flush
        _, kind, size = output.readline.split
        raise path unless kind == 'blob'
        bytes = output.read(Integer(size)).force_encoding('UTF-8')
        raise path unless output.read(1) == "\n"
        target = path.sub(/\.yaml\z/, '.json')
        raise "Old source remains: #{path}" if File.exist?(path)
        actual = PinnedData.mapping(File.read(target))
        raise "Changed meaning: #{target}" unless expected(path, bytes).eql?(actual)
      end
      input.close
      raise 'Git blob lookup failed' unless process.value.success?
    end
    puts "Verified #{files.size} migrated files against #{revision}"
  end
end

if $PROGRAM_NAME == __FILE__
  abort 'Run at repository root with a full baseline commit ID' unless ARGV.length == 1 && ARGV.first.match?(/\A[0-9a-f]{40}\z/)
  Migration.compare(ARGV.first)
end
