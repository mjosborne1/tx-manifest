# FHIR Resource Manifest Generator

A Python tool for fetching FHIR resources from a server and generating TSV manifests with metadata about terminology and structure definition resources.

## Overview

This application connects to FHIR servers to retrieve bundles of resources and extracts key metadata into a tab-separated values (TSV) file. It's particularly designed for terminology management and FHIR implementation guide development, focusing on resources like StructureDefinition, CodeSystem, ValueSet, ConceptMap, NamingSystem, and Bundle.

## Features

- **Multi-resource fetching**: Retrieves multiple FHIR resource types in a single run
- **Pagination support**: Automatically handles server pagination for large result sets
- **Configurable servers**: Uses configuration files to specify FHIR server endpoints
- **Comprehensive metadata**: Extracts 10 key fields from each resource
- **Flexible output**: Customizable output directory and filename
- **Error handling**: Robust error handling for network issues and malformed responses

## Installation

1. **Clone or download** the application files
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

### Config File Setup

The application uses a `config.ini` file to specify the FHIR server. On first run, it will create a default configuration:

```ini
[fhir]
server_uri = https://hapi.fhir.org/baseR4
```

**Popular FHIR servers you can use:**
- `https://hapi.fhir.org/baseR4` (HAPI FHIR test server)
- `https://server.fire.ly/r4` (Firely server)
- `https://r4.smarthealthit.org` (SMART Health IT)
- `http://localhost:8080/fhir` (local server)

### Directory Structure

Default output directory: `$HOME/data/tx-manifest/`

The application will automatically create this directory if it doesn't exist.

## Usage

### Basic Usage

```bash
# Fetch default resource types with default settings
python main.py
```

### Custom Resource Types

```bash
# Fetch specific resource types
python main.py --resource-types StructureDefinition ValueSet CodeSystem

# Fetch all terminology resources
python main.py --resource-types StructureDefinition CodeSystem ValueSet ConceptMap NamingSystem Bundle OperationDefinition
```

### Custom Output Options

```bash
# Custom output directory
python main.py --output-dir /path/to/output

# Custom output filename
python main.py --output-file my-manifest.tsv

# Both custom directory and filename
python main.py --output-dir /custom/path --output-file terminology-resources.tsv
```

### Custom Configuration

```bash
# Use a different config file
python main.py --config /path/to/my-config.ini
```

### Complete Example

```bash
# Comprehensive example
python main.py \
  --config ./production-config.ini \
  --output-dir ./manifests \
  --output-file "ig-resources-$(date +%Y%m%d).tsv" \
  --resource-types StructureDefinition ValueSet CodeSystem ConceptMap
```

## Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--output-dir` | Output directory for manifest file | `$HOME/data/tx-manifest` |
| `--output-file` | Output filename | `fhir-manifest-YYYYMMDD-HHMMSS.tsv` |
| `--config` | Configuration file path | `config.ini` |
| `--resource-types` | FHIR resource types to fetch | `StructureDefinition CodeSystem ValueSet ConceptMap NamingSystem Bundle` |

## Output Format

The generated TSV file contains the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| `resourceType` | FHIR resource type | `StructureDefinition` |
| `id` | Resource identifier | `patient-birthdate` |
| `name` | Resource name | `PatientBirthDate` |
| `title` | Human-readable title | `Patient Birth Date Extension` |
| `lastUpdated` | Last modification timestamp | `2023-08-07T10:30:00Z` |
| `description` | Resource description | `Extension for patient birth date` |
| `url` | Canonical URL | `http://example.org/fhir/StructureDefinition/patient-birthdate` |
| `publisher` | Publishing organization | `Example Healthcare Organization` |
| `version` | Business version | `1.0.0` |
| `status` | Publication status | `active` |

## Example Output

```tsv
resourceType	id	name	title	lastUpdated	description	url	publisher	version	status
StructureDefinition	patient-extension	PatientExtension	Patient Demographics Extension	2023-08-07T10:30:00Z	Additional patient demographic fields	http://example.org/fhir/StructureDefinition/patient-extension	Example Org	1.0.0	active
ValueSet	diagnosis-codes	DiagnosisCodes	Primary Diagnosis Codes	2023-08-07T09:15:00Z	Codes for primary diagnosis classification	http://example.org/fhir/ValueSet/diagnosis-codes	Example Org	2.1.0	active
```

## Resource Types

### Default Resource Types
The application defaults to fetching terminology and structure definition resources:

- **StructureDefinition**: Defines structure and constraints for FHIR resources
- **CodeSystem**: Defines sets of codes with meanings
- **ValueSet**: Defines sets of codes drawn from code systems
- **ConceptMap**: Defines mappings between concepts from different code systems
- **NamingSystem**: Defines identifier or code system identification
- **Bundle**: Collections of resources

### Additional Resource Types
You can specify any valid FHIR resource type:
- `OperationDefinition`
- `SearchParameter`
- `CapabilityStatement`
- `ImplementationGuide`
- And more...

## Error Handling

The application includes comprehensive error handling for:

- **Network connectivity issues**: Graceful handling of connection timeouts and server errors
- **Authentication problems**: Clear error messages for authentication failures
- **Malformed responses**: Robust parsing of FHIR bundles
- **File system errors**: Directory creation and file writing permissions
- **Configuration errors**: Validation of config file format and required fields

## Troubleshooting

### Common Issues

1. **"Import requests could not be resolved"**
   ```bash
   pip install requests
   ```

2. **"Permission denied" when creating output directory**
   ```bash
   # Use a directory you have write permissions to
   python main.py --output-dir ./output
   ```

3. **"Connection refused" or network errors**
   - Check your internet connection
   - Verify the FHIR server URL in `config.ini`
   - Try a different FHIR server

4. **Empty results**
   - The server may not have the requested resource types
   - Try different resource types: `--resource-types Patient Observation`
   - Check server documentation for available resources

### Debug Mode

For troubleshooting, you can modify the script to add more verbose logging by adding print statements or using Python's logging module.

## Requirements

- **Python 3.7+**
- **requests library** (see `requirements.txt`)

## License

This project is provided as-is for educational and development purposes.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve the functionality.

## Support

For questions or issues:
1. Check the troubleshooting section above
2. Review the FHIR server documentation
3. Verify your configuration file settings
4. Test with a known working FHIR server like `https://hapi.fhir.org/baseR4`
