from typing import List, Dict, Any

class LogSummarizer:
    """
    Generates concise, human-readable summaries and explanations of log content.
    """

    def generate_summary(
        self,
        segments: List[Dict[str, Any]],
        insights: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive summary of the log analysis.

        Returns:
            Dictionary with overview, key_findings, anomalies, recommendations
        """
        summary = {
            'overview': self._generate_overview(segments, insights),
            'key_findings': self._generate_key_findings(segments, insights),
            'anomalies': self._format_anomalies(insights.get('anomalies', [])),
            'recommendations': self._generate_recommendations(insights)
        }

        return summary

    def _generate_overview(self, segments: List[Dict[str, Any]], insights: Dict[str, Any]) -> str:
        """Generate high-level overview of the log."""
        total_entries = len(segments)
        error_count = len(insights.get('errors', []))
        warning_count = len(insights.get('warnings', []))
        sources = insights.get('sources', [])
        timestamps = insights.get('timestamps', [])

        # Determine time range
        time_range = ""
        if len(timestamps) >= 2:
            time_range = f" spanning from {timestamps[0]} to {timestamps[-1]}"

        # Determine primary activity
        activity_desc = "general system activity"
        if error_count > total_entries * 0.5:
            activity_desc = "significant error activity"
        elif warning_count > total_entries * 0.3:
            activity_desc = "warning-heavy operations"
        elif error_count == 0:
            activity_desc = "clean operations with no errors"

        # Build overview
        overview = f"This log contains {total_entries} entries"
        if time_range:
            overview += time_range

        overview += f", documenting {activity_desc}."

        if sources:
            overview += f" Activity recorded from {len(sources)} source(s): {', '.join(sources[:3])}"
            if len(sources) > 3:
                overview += f" and {len(sources) - 3} more"
            overview += "."

        if error_count > 0:
            overview += f" {error_count} error(s) detected."
        if warning_count > 0:
            overview += f" {warning_count} warning(s) present."

        return overview

    def _generate_key_findings(
        self,
        segments: List[Dict[str, Any]],
        insights: Dict[str, Any]
    ) -> List[str]:
        """Generate list of key findings."""
        findings = []

        errors = insights.get('errors', [])
        warnings = insights.get('warnings', [])
        metrics = insights.get('metrics', {})
        anomalies = insights.get('anomalies', [])

        # Error findings
        if errors:
            error_types = self._categorize_errors(errors)
            for error_type, count in list(error_types.items())[:3]:
                findings.append(f"Found {count} {error_type} error(s)")

        # Warning findings
        if warnings:
            findings.append(f"System generated {len(warnings)} warning message(s)")

        # Metrics findings
        status_codes = metrics.get('status_codes', {})
        if status_codes:
            total_requests = sum(status_codes.values())
            findings.append(f"Processed {total_requests} request(s) with status codes")

        response_time_stats = metrics.get('response_time_stats', {})
        if response_time_stats:
            avg_time = response_time_stats.get('avg', 0)
            max_time = response_time_stats.get('max', 0)
            findings.append(
                f"Response times: avg {avg_time:.2f}ms, max {max_time:.2f}ms"
            )

        # High-severity anomalies
        high_severity_anomalies = [
            a for a in anomalies if a.get('severity') == 'high'
        ]
        if high_severity_anomalies:
            findings.append(
                f"Detected {len(high_severity_anomalies)} high-severity anomaly/anomalies"
            )

        # Data structure findings
        has_nested = any(
            isinstance(v, (dict, list)) for s in segments for v in s.values()
        )
        if has_nested:
            findings.append("Log contains nested data structures")

        # Completeness findings
        entries_with_timestamp = sum(
            1 for s in segments if any(
                k in s for k in ['timestamp', 'time', 'datetime']
            )
        )
        if entries_with_timestamp < len(segments) * 0.5:
            findings.append(
                f"Only {entries_with_timestamp} of {len(segments)} entries have timestamps"
            )

        return findings[:10]  # Return top 10 findings

    def _categorize_errors(self, errors: List[Dict[str, Any]]) -> Dict[str, int]:
        """Categorize errors by type."""
        error_types = {}

        for error in errors:
            # Try to determine error type
            error_type = "general"

            message = str(error.get('message', error.get('msg', ''))).lower()

            if 'timeout' in message:
                error_type = "timeout"
            elif 'connection' in message or 'network' in message:
                error_type = "connection"
            elif 'permission' in message or 'forbidden' in message or 'unauthorized' in message:
                error_type = "permission"
            elif 'not found' in message or '404' in message:
                error_type = "not found"
            elif 'database' in message or 'sql' in message or 'query' in message:
                error_type = "database"
            elif 'null' in message or 'undefined' in message:
                error_type = "null reference"
            elif 'syntax' in message or 'parse' in message:
                error_type = "syntax"
            elif 'memory' in message:
                error_type = "memory"

            error_types[error_type] = error_types.get(error_type, 0) + 1

        # Sort by count
        return dict(sorted(error_types.items(), key=lambda x: x[1], reverse=True))

    def _format_anomalies(self, anomalies: List[Dict[str, Any]]) -> List[str]:
        """Format anomalies into readable strings."""
        formatted = []

        for anomaly in anomalies:
            desc = anomaly.get('description', 'Unknown anomaly')
            severity = anomaly.get('severity', 'unknown')
            formatted.append(f"[{severity.upper()}] {desc}")

        return formatted

    def _generate_recommendations(self, insights: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations based on insights."""
        recommendations = []

        errors = insights.get('errors', [])
        warnings = insights.get('warnings', [])
        anomalies = insights.get('anomalies', [])

        # Error-based recommendations
        if len(errors) > 20:
            recommendations.append(
                "High error count detected - investigate root causes and implement error handling"
            )

        # Check for specific error patterns
        error_messages = [str(e.get('message', '')) for e in errors]
        if any('timeout' in msg.lower() for msg in error_messages):
            recommendations.append(
                "Timeout errors detected - consider increasing timeout limits or optimizing slow operations"
            )

        if any('connection' in msg.lower() for msg in error_messages):
            recommendations.append(
                "Connection errors found - verify network stability and service availability"
            )

        # Anomaly-based recommendations
        for anomaly in anomalies:
            if anomaly.get('type') == 'high_error_rate':
                recommendations.append(
                    "High error rate - immediate investigation recommended"
                )
            elif anomaly.get('type') == 'response_time_spike':
                recommendations.append(
                    "Performance degradation detected - profile and optimize slow operations"
                )
            elif anomaly.get('type') == 'repeated_error':
                recommendations.append(
                    "Repeated errors indicate a persistent issue - prioritize fixing the root cause"
                )

        # General recommendations
        if len(warnings) > 50:
            recommendations.append(
                "Large number of warnings - review and address to prevent potential issues"
            )

        if not recommendations:
            recommendations.append(
                "Log appears healthy - continue monitoring for any changes in patterns"
            )

        return recommendations[:5]  # Return top 5 recommendations
