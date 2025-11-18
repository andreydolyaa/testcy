import json
from typing import List, Dict, Any, Union

class LogSplitter:
    """
    Automatically splits large JSON logs into readable structured segments.
    Handles various JSON formats: arrays, nested objects, multiline entries, etc.
    """

    def split_log(self, raw_content: str) -> List[Dict[str, Any]]:
        """
        Main method to split and parse log content.

        Args:
            raw_content: Raw JSON string content

        Returns:
            List of parsed log segments
        """
        try:
            # Try to parse as JSON
            parsed = json.loads(raw_content)

            # If it's already an array, split it
            if isinstance(parsed, list):
                return self._process_array(parsed)

            # If it's an object, extract entries
            elif isinstance(parsed, dict):
                return self._process_object(parsed)

            # If it's a primitive, wrap it
            else:
                return [{"data": parsed, "type": "primitive"}]

        except json.JSONDecodeError:
            # Try to handle multiline JSON entries
            return self._handle_multiline_json(raw_content)

    def _process_array(self, data: List[Any]) -> List[Dict[str, Any]]:
        """Process JSON array - flatten and normalize entries."""
        segments = []

        for idx, item in enumerate(data):
            if isinstance(item, dict):
                # Add index for tracking
                item_copy = item.copy()
                if '_index' not in item_copy:
                    item_copy['_index'] = idx
                segments.append(item_copy)
            elif isinstance(item, list):
                # Nested array - recursively process
                segments.extend(self._process_array(item))
            else:
                # Primitive value in array
                segments.append({
                    'value': item,
                    '_index': idx,
                    'type': 'primitive'
                })

        return segments

    def _process_object(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process JSON object - extract meaningful segments."""
        segments = []

        # Common log array keys
        log_keys = ['logs', 'entries', 'events', 'records', 'data', 'items', 'messages']

        # Check if object contains log arrays
        for key in log_keys:
            if key in data and isinstance(data[key], list):
                return self._process_array(data[key])

        # Check for nested structures
        for key, value in data.items():
            if isinstance(value, list) and len(value) > 0:
                # This looks like a log array
                nested_segments = self._process_array(value)
                for segment in nested_segments:
                    segment['_source_key'] = key
                segments.extend(nested_segments)
            elif isinstance(value, dict):
                # Nested object - recursively process
                nested_segments = self._process_object(value)
                for segment in nested_segments:
                    segment['_parent_key'] = key
                segments.extend(nested_segments)

        # If no nested structures found, treat the whole object as one segment
        if not segments:
            segments.append(data)

        return segments

    def _handle_multiline_json(self, content: str) -> List[Dict[str, Any]]:
        """Handle multiline JSON entries (newline-delimited JSON)."""
        segments = []
        lines = content.strip().split('\n')

        for idx, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue

            try:
                parsed = json.loads(line)
                if isinstance(parsed, dict):
                    parsed['_line'] = idx + 1
                    segments.append(parsed)
                else:
                    segments.append({
                        'data': parsed,
                        '_line': idx + 1,
                        'type': 'primitive'
                    })
            except json.JSONDecodeError:
                # Not valid JSON, store as text
                segments.append({
                    'raw_text': line,
                    '_line': idx + 1,
                    'type': 'raw'
                })

        return segments

    def normalize_segments(self, segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalize segments to have consistent structure.
        Extract common fields like timestamp, level, message, etc.
        """
        normalized = []

        for segment in segments:
            normalized_segment = segment.copy()

            # Try to extract common fields
            timestamp = self._extract_timestamp(segment)
            if timestamp:
                normalized_segment['timestamp'] = timestamp

            level = self._extract_level(segment)
            if level:
                normalized_segment['level'] = level

            message = self._extract_message(segment)
            if message:
                normalized_segment['message'] = message

            source = self._extract_source(segment)
            if source:
                normalized_segment['source'] = source

            normalized.append(normalized_segment)

        return normalized

    def _extract_timestamp(self, segment: Dict[str, Any]) -> str:
        """Extract timestamp from various possible fields."""
        timestamp_keys = ['timestamp', 'time', 'datetime', 'date', '@timestamp', 'created_at', 'ts']

        for key in timestamp_keys:
            if key in segment:
                return str(segment[key])

        return None

    def _extract_level(self, segment: Dict[str, Any]) -> str:
        """Extract log level from various possible fields."""
        level_keys = ['level', 'severity', 'priority', 'type', 'levelname', 'log_level']

        for key in level_keys:
            if key in segment:
                return str(segment[key]).upper()

        # Try to infer from message
        if 'message' in segment or 'msg' in segment:
            msg = str(segment.get('message', segment.get('msg', ''))).lower()
            if 'error' in msg or 'exception' in msg or 'fatal' in msg:
                return 'ERROR'
            elif 'warn' in msg:
                return 'WARNING'
            elif 'info' in msg:
                return 'INFO'

        return None

    def _extract_message(self, segment: Dict[str, Any]) -> str:
        """Extract message from various possible fields."""
        message_keys = ['message', 'msg', 'text', 'description', 'event', 'log']

        for key in message_keys:
            if key in segment:
                return str(segment[key])

        return None

    def _extract_source(self, segment: Dict[str, Any]) -> str:
        """Extract source identifier from various possible fields."""
        source_keys = ['source', 'logger', 'service', 'component', 'module', 'name', 'application']

        for key in source_keys:
            if key in segment:
                return str(segment[key])

        return None
