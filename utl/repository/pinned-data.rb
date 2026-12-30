# Active manifests are JSON. Only the migration audit and historical Git
# objects may supply YAML. Keep the original Git object IDs as evidence.
require 'date'
require 'digest'
require 'json'
require 'yaml'

module PinnedData
  class Invalid < StandardError; end

  class UniqueKeys < Hash
    def []=(key, value)
      raise Invalid, "duplicate JSON key #{key}" if key?(key)
      super
    end
  end

  def self.mapping(bytes)
    value = JSON.parse(bytes, object_class: UniqueKeys)
    raise Invalid, 'expected a JSON object' unless value.is_a?(Hash)
    value
  rescue JSON::ParserError => e
    raise Invalid, e.message
  end

  def self.blob_id(bytes)
    Digest::SHA1.hexdigest("blob #{bytes.bytesize}\0".b + bytes.b)
  end

  def self.current_metadata(bytes)
    data = mapping(bytes)
    raise Invalid, 'obsolete owner in capability metadata' if data.key?('owner')
    data
  end

  # Call only after establishing the historical path and object ID. YAML
  # needs conversion. In JSON, preserve every byte outside the old field.
  def self.historical_copy?(path, oid, original, copy)
    raise Invalid, "historical blob differs from #{oid}" unless blob_id(original) == oid
    yaml = path.end_with?('.meta.yaml')
    data = mapping(yaml ? legacy_json(original) : original)
    data.delete('owner')
    data.eql?(current_metadata(copy)) && (yaml || original.b.sub(/^  "owner": .+,\n/, '') == copy.b)
  end

  def self.legacy_json(bytes)
    documents = Psych.parse_stream(bytes).children
    unless documents.one? && documents.first.root.is_a?(Psych::Nodes::Mapping)
      raise Invalid, 'expected one historical YAML mapping'
    end
    value = YAML.safe_load(bytes, permitted_classes: [Date])
    check_node(documents.first.root, value)
    # Historical inventories scoped citations in comments above source lists.
    match = bytes.match(/^sources:\s*\n  # (Sources for (?:prioritizing AI initiatives|the AI application of this contract)\.)$/)
    if match
      raise Invalid, 'ambiguous source scope' if value.key?('source_scope')
      value['source_scope'] = match[1]
    end
    JSON.pretty_generate(value) + "\n"
  rescue Psych::Exception, JSON::GeneratorError => e
    raise Invalid, e.message
  end

  # Compare keys before and after implicit YAML type resolution. For
  # example, the plain keys 'true' and 'yes' can collapse into a single key.
  def self.check_node(node, value)
    if node.is_a?(Psych::Nodes::Mapping)
      raise Invalid, 'expected a YAML object' unless value.is_a?(Hash)
      keys = node.children.each_slice(2).map do |key, child|
        unless key.is_a?(Psych::Nodes::Scalar) && key.value != '<<' && value.key?(key.value)
          raise Invalid, 'non-string, complex or merged YAML key'
        end
        check_node(child, value[key.value])
        key.value
      end
      raise Invalid, 'duplicate YAML key' unless keys.uniq == keys
    elsif node.is_a?(Psych::Nodes::Sequence)
      node.children.each_with_index { |child, i| check_node(child, value[i]) }
    end
  end
  private_class_method :check_node
end
