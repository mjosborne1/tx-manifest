#!/usr/bin/env python3
"""
FHIR Resource Manifest Generator

This script fetches FHIR resources from a server and generates a TSV manifest
with metadata about the resources.
"""

import argparse
import configparser
import csv
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urljoin

import requests


class FHIRResourceFetcher:
    """Class to handle FHIR resource fetching and manifest generation."""
    
    def __init__(self, server_uri: str):
        """Initialize the FHIR resource fetcher.
        
        Args:
            server_uri: Base URI of the FHIR server
        """
        self.server_uri = server_uri.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/fhir+json',
            'Content-Type': 'application/fhir+json'
        })
    
    def fetch_resource_bundle(self, resource_type: str, page_size: int = 100) -> List[Dict]:
        """Fetch all resources of a given type from the FHIR server.
        
        Args:
            resource_type: The FHIR resource type to fetch (e.g., 'Patient', 'Observation')
            page_size: Number of resources to fetch per page
            
        Returns:
            List of FHIR resource dictionaries
        """
        resources = []
        url = f"{self.server_uri}/{resource_type}"
        params = {
            '_count': page_size,
            '_format': 'json'
        }
        
        while url:
            try:
                print(f"Fetching: {url}")
                response = self.session.get(url, params=params if url == f"{self.server_uri}/{resource_type}" else None)
                response.raise_for_status()
                
                bundle = response.json()
                
                # Extract resources from the bundle
                if 'entry' in bundle:
                    for entry in bundle['entry']:
                        if 'resource' in entry:
                            resources.append(entry['resource'])
                
                # Check for next page
                url = None
                if 'link' in bundle:
                    for link in bundle['link']:
                        if link.get('relation') == 'next':
                            url = link.get('url')
                            params = None  # Don't use params for subsequent requests
                            break
                            
            except requests.exceptions.RequestException as e:
                print(f"Error fetching resources: {e}", file=sys.stderr)
                break
        
        print(f"Fetched {len(resources)} {resource_type} resources")
        return resources
    
    def extract_metadata(self, resource: Dict) -> Dict[str, str]:
        """Extract metadata from a FHIR resource.
        
        Args:
            resource: FHIR resource dictionary
            
        Returns:
            Dictionary with extracted metadata
        """
        metadata = {
            'resourceType': resource.get('resourceType', ''),
            'id': resource.get('id', ''),
            'name': '',
            'title': '',
            'lastUpdated': '',
            'description': '',
            'url': '',
            'publisher': '',
            'version': '',
            'status': ''
        }
        
        # Extract lastUpdated from meta
        if 'meta' in resource and 'lastUpdated' in resource['meta']:
            metadata['lastUpdated'] = resource['meta']['lastUpdated']
        
        # Extract name (varies by resource type)
        if 'name' in resource:
            if isinstance(resource['name'], list) and resource['name']:
                # Handle HumanName or string arrays
                first_name = resource['name'][0]
                if isinstance(first_name, dict):
                    # HumanName format
                    name_parts = []
                    if 'given' in first_name:
                        name_parts.extend(first_name['given'])
                    if 'family' in first_name:
                        name_parts.append(first_name['family'])
                    metadata['name'] = ' '.join(name_parts)
                else:
                    metadata['name'] = str(first_name)
            elif isinstance(resource['name'], str):
                metadata['name'] = resource['name']
        
        # Extract title
        if 'title' in resource:
            metadata['title'] = str(resource['title'])
        
        # Extract description
        if 'description' in resource:
            metadata['description'] = str(resource['description'])
        elif 'text' in resource and 'div' in resource['text']:
            # Use narrative text as description if available
            import re
            text_content = re.sub(r'<[^>]+>', '', resource['text']['div'])
            metadata['description'] = text_content.strip()[:200]  # Limit length
        
        # Extract url
        if 'url' in resource:
            metadata['url'] = str(resource['url'])
        
        # Extract publisher
        if 'publisher' in resource:
            metadata['publisher'] = str(resource['publisher'])
        
        # Extract version
        if 'version' in resource:
            metadata['version'] = str(resource['version'])
        
        # Extract status
        if 'status' in resource:
            metadata['status'] = str(resource['status'])
        
        return metadata
    
    def generate_manifest(self, resource_types: List[str], output_file: Path) -> None:
        """Generate a TSV manifest file for the specified resource types.
        
        Args:
            resource_types: List of FHIR resource types to fetch
            output_file: Path to the output TSV file
        """
        # Ensure output directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        all_metadata = []
        
        for resource_type in resource_types:
            print(f"\nProcessing {resource_type} resources...")
            resources = self.fetch_resource_bundle(resource_type)
            
            for resource in resources:
                metadata = self.extract_metadata(resource)
                all_metadata.append(metadata)
        
        # Write to TSV file
        if all_metadata:
            fieldnames = ['resourceType', 'id', 'name', 'title', 'lastUpdated', 'description', 'url', 'publisher', 'version', 'status']
            
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter='\t')
                writer.writeheader()
                writer.writerows(all_metadata)
            
            print(f"\nManifest written to: {output_file}")
            print(f"Total resources processed: {len(all_metadata)}")
        else:
            print("No resources found to write to manifest.")


def load_config(config_file: Path) -> str:
    """Load FHIR server configuration from file.
    
    Args:
        config_file: Path to the configuration file
        
    Returns:
        FHIR server URI
    """
    if not config_file.exists():
        # Create a default config file
        config = configparser.ConfigParser()
        config['fhir'] = {
            'server_uri': 'https://hapi.fhir.org/baseR4'
        }
        
        with open(config_file, 'w') as f:
            config.write(f)
        
        print(f"Created default config file: {config_file}")
        print("Please edit the config file to set your FHIR server URI.")
    
    config = configparser.ConfigParser()
    config.read(config_file)
    
    if 'fhir' not in config or 'server_uri' not in config['fhir']:
        raise ValueError("Invalid config file. Must contain [fhir] section with server_uri.")
    
    return config['fhir']['server_uri']


def main():
    """Main function to parse arguments and run the manifest generator."""
    parser = argparse.ArgumentParser(
        description="Generate a TSV manifest of FHIR resources from a server"
    )
    
    # Default output directory
    default_output_dir = Path(os.path.join(Path.home(), "data", "tx-manifest"))
    
    parser.add_argument(
        '--output-dir',
        type=Path,
        default=default_output_dir,
        help=f"Output directory for the manifest file (default: {default_output_dir})"
    )
    
    parser.add_argument(
        '--output-file',
        type=str,
        default=None,
        help="Output filename (default: fhir-manifest-YYYYMMDD-HHMMSS.tsv)"
    )
    
    parser.add_argument(
        '--config',
        type=Path,
        default=Path('config.ini'),
        help="Configuration file path (default: config.ini)"
    )
    
    parser.add_argument(
        '--resource-types',
        nargs='+',
        default=['StructureDefinition', 'CodeSystem', 'ValueSet', 'ConceptMap', 'NamingSystem', 'Bundle'],
        help="FHIR resource types to fetch (default: StructureDefinition CodeSystem ValueSet ConceptMap NamingSystem Bundle)"
    )
    
    args = parser.parse_args()
    
    try:
        # Ensure output directory exists
        args.output_dir.mkdir(parents=True, exist_ok=True)
        print(f"Output directory: {args.output_dir}")
        
        # Load server configuration
        server_uri = load_config(args.config)
        print(f"Using FHIR server: {server_uri}")
        
        # Generate output filename if not provided
        if args.output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            args.output_file = f"fhir-manifest-{timestamp}.tsv"
        
        output_path = Path(os.path.join(args.output_dir, args.output_file))
        
        # Initialize fetcher and generate manifest
        fetcher = FHIRResourceFetcher(server_uri)
        fetcher.generate_manifest(args.resource_types, output_path)
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
