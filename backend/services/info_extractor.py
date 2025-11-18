import re
from typing import List, Dict, Any
from collections import Counter

class InformationExtractor:
    """
    Dynamically extracts useful, interesting, or anomalous information from log segments.
    """

    def extract_insights(self, segments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Main method to extract insights from log segments.

        Returns:
            Dictionary containing errors, warnings, metrics, timestamps, sources, anomalies
        """
        insights = {
            'errors': [],
            'warnings': [],
            'metrics': {},
            'timestamps': [],
            'sources': [],
            'anomalies': []
        }

        # Extract errors
        insights['errors'] = self._extract_errors(segments)

        # Extract warnings
        insights['warnings'] = self._extract_warnings(segments)

        # Extract metrics
        insights['metrics'] = self._extract_metrics(segments)

        # Extract timestamps
        insights['timestamps'] = self._extract_timestamps(segments)

        # Extract sources
        insights['sources'] = self._extract_sources(segments)

        # Detect anomalies
        insights['anomalies'] = self._detect_anomalies(segments, insights)

        return insights

    def _extract_errors(self, segments: List[Dict[str, Any]]) -> List[Any]:
        """Extract all error-related entries."""
        errors = []

        for segment in segments:
            # Check level field
            level = segment.get('level', '').lower()
            if 'error' in level or 'fatal' in level or 'exception' in level:
                errors.append(segment)
                continue

            # Check message content
            message = str(segment.get('message', segment.get('msg', ''))).lower()
            if any(keyword in message for keyword in ['error', 'exception', 'fatal', 'failed', 'failure']):
                errors.append(segment)
                continue

            # Check for exception/error fields
            if any(key in segment for key in ['error', 'exception', 'error_message', 'stack_trace']):
                errors.append(segment)

        return errors[:50]  # Limit to 50 most recent errors

    def _extract_warnings(self, segments: List[Dict[str, Any]]) -> List[Any]:
        """Extract all warning-related entries."""
        warnings = []

        for segment in segments:
            level = segment.get('level', '').lower()
            if 'warn' in level:
                warnings.append(segment)
                continue

            message = str(segment.get('message', segment.get('msg', ''))).lower()
            if 'warn' in message or 'warning' in message:
                warnings.append(segment)

        return warnings[:50]

    def _extract_metrics(self, segments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract numeric metrics and statistics."""
        metrics = {
            'numeric_values': {},
            'status_codes': Counter(),
            'response_times': [],
            'counts': {}
        }

        for segment in segments:
            # Extract numeric fields
            for key, value in segment.items():
                if isinstance(value, (int, float)) and not key.startswith('_'):
                    if key not in metrics['numeric_values']:
                        metrics['numeric_values'][key] = []
                    metrics['numeric_values'][key].append(value)

            # Extract status codes
            if 'status_code' in segment or 'status' in segment:
                code = segment.get('status_code', segment.get('status'))
                if isinstance(code, (int, str)):
                    metrics['status_codes'][str(code)] += 1

            # Extract response times
            for time_key in ['response_time', 'duration', 'elapsed', 'latency']:
                if time_key in segment:
                    value = segment[time_key]
                    if isinstance(value, (int, float)):
                        metrics['response_times'].append(value)

        # Calculate statistics for numeric values
        for key, values in metrics['numeric_values'].items():
            if values:
                metrics['counts'][key] = {
                    'min': min(values),
                    'max': max(values),
                    'avg': sum(values) / len(values),
                    'count': len(values)
                }

        # Convert Counter to dict
        metrics['status_codes'] = dict(metrics['status_codes'])

        # Calculate response time stats
        if metrics['response_times']:
            rt = metrics['response_times']
            metrics['response_time_stats'] = {
                'min': min(rt),
                'max': max(rt),
                'avg': sum(rt) / len(rt),
                'count': len(rt)
            }

        return metrics

    def _extract_timestamps(self, segments: List[Dict[str, Any]]) -> List[str]:
        """Extract unique timestamps."""
        timestamps = []

        timestamp_keys = ['timestamp', 'time', 'datetime', 'date', '@timestamp', 'created_at']

        for segment in segments:
            for key in timestamp_keys:
                if key in segment:
                    timestamps.append(str(segment[key]))
                    break

        return list(set(timestamps))[:100]  # Unique timestamps, limit to 100

    def _extract_sources(self, segments: List[Dict[str, Any]]) -> List[str]:
        """Extract unique sources/services."""
        sources = []

        source_keys = ['source', 'logger', 'service', 'component', 'module', 'application']

        for segment in segments:
            for key in source_keys:
                if key in segment:
                    sources.append(str(segment[key]))
                    break

        return list(set(sources))

    def _detect_anomalies(self, segments: List[Dict[str, Any]], insights: Dict[str, Any]) -> List[Any]:
        """Detect anomalies and unusual patterns."""
        anomalies = []

        # Check for high error rate
        error_count = len(insights['errors'])
        total_count = len(segments)
        if total_count > 0:
            error_rate = error_count / total_count
            if error_rate > 0.3:  # More than 30% errors
                anomalies.append({
                    'type': 'high_error_rate',
                    'description': f'High error rate detected: {error_rate * 100:.1f}%',
                    'severity': 'high'
                })

        # Check for response time spikes
        response_times = insights['metrics'].get('response_times', [])
        if len(response_times) > 10:
            avg_time = sum(response_times) / len(response_times)
            max_time = max(response_times)
            if max_time > avg_time * 10:  # 10x slower than average
                anomalies.append({
                    'type': 'response_time_spike',
                    'description': f'Response time spike detected: max {max_time:.2f} vs avg {avg_time:.2f}',
                    'severity': 'medium'
                })

        # Check for repeated errors
        error_messages = []
        for error in insights['errors']:
            msg = error.get('message', error.get('msg', ''))
            if msg:
                error_messages.append(str(msg))

        if error_messages:
            error_counts = Counter(error_messages)
            for msg, count in error_counts.most_common(5):
                if count > 10:
                    anomalies.append({
                        'type': 'repeated_error',
                        'description': f'Repeated error ({count} times): {msg[:100]}',
                        'severity': 'high'
                    })

        # Check for missing timestamps
        entries_with_timestamps = len(insights['timestamps'])
        if entries_with_timestamps < total_count * 0.5:
            anomalies.append({
                'type': 'missing_timestamps',
                'description': f'Many entries missing timestamps: {total_count - entries_with_timestamps} of {total_count}',
                'severity': 'low'
            })

        # Check for HTTP error status codes
        status_codes = insights['metrics'].get('status_codes', {})
        for code, count in status_codes.items():
            if code.startswith('5') and count > 5:  # 5xx errors
                anomalies.append({
                    'type': 'http_server_errors',
                    'description': f'Multiple HTTP {code} errors: {count} occurrences',
                    'severity': 'high'
                })
            elif code.startswith('4') and count > 20:  # Many 4xx errors
                anomalies.append({
                    'type': 'http_client_errors',
                    'description': f'High number of HTTP {code} errors: {count} occurrences',
                    'severity': 'medium'
                })

        return anomalies
