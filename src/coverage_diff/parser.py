"""Parse coverage files in multiple formats."""
import json
from pathlib import Path
from typing import Dict, Any
from xml.etree import ElementTree as ET

class CoverageParser:
    """Parse coverage reports in various formats."""
    
    def parse(self, file_path: Path, format_type: str) -> Dict[str, Any]:
        """Parse coverage file based on format type."""
        if format_type == 'json':
            return self._parse_json(file_path)
        elif format_type == 'lcov':
            return self._parse_lcov(file_path)
        elif format_type == 'cobertura':
            return self._parse_cobertura(file_path)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
    
    def _parse_json(self, file_path: Path) -> Dict[str, Any]:
        """Parse coverage.py JSON format."""
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        result = {}
        files = data.get('files', {})
        
        for file_name, file_data in files.items():
            executed = file_data.get('executed_lines', [])
            missing = file_data.get('missing_lines', [])
            
            lines = {}
            for line in executed:
                lines[line] = 1
            for line in missing:
                lines[line] = 0
            
            result[file_name] = {
                'lines': lines,
                'summary': file_data.get('summary', {})
            }
        
        return result
    
    def _parse_lcov(self, file_path: Path) -> Dict[str, Any]:
        """Parse LCOV format."""
        result = {}
        current_file = None
        
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line.startswith('SF:'):
                    current_file = line[3:]
                    result[current_file] = {'lines': {}, 'summary': {}}
                elif line.startswith('DA:') and current_file:
                    parts = line[3:].split(',')
                    if len(parts) >= 2:
                        line_num = int(parts[0])
                        hit_count = int(parts[1])
                        result[current_file]['lines'][line_num] = hit_count
        
        return result
    
    def _parse_cobertura(self, file_path: Path) -> Dict[str, Any]:
        """Parse Cobertura XML format."""
        tree = ET.parse(file_path)
        root = tree.getroot()
        result = {}
        
        for package in root.findall('.//package'):
            for cls in package.findall('.//class'):
                filename = cls.get('filename')
                if filename:
                    result[filename] = {'lines': {}, 'summary': {}}
                    
                    for line in cls.findall('.//line'):
                        line_num = int(line.get('number', 0))
                        hits = int(line.get('hits', 0))
                        result[filename]['lines'][line_num] = hits
        
        return result