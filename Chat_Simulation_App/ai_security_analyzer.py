# Chat_Simulation_App/ai_security_analyzer.py
"""
AI-Assisted Security Analysis Module
Analyzes encryption patterns and provides security strength metrics
"""

import json
from datetime import datetime
from collections import Counter
import math


class AISecurityAnalyzer:
    """
    Intelligent security analysis for encryption patterns.
    Uses statistical analysis and pattern detection (not ML models).
    """

    def __init__(self):
        self.analysis_history = []

    def analyze_encryption_strength(self, messages):
        """
        Analyze encrypted messages for security metrics.

        Args:
            messages: List of encrypted message documents

        Returns:
            dict: Security analysis results
        """
        if not messages:
            return {
                'security_score': 0,
                'risk_level': 'NO_DATA',
                'analysis': 'No messages to analyze'
            }

        # Extract ciphertexts and key indices
        ciphertexts = [msg.get('encrypted_message', '') for msg in messages]
        key_indices = [msg.get('key_index', 0) for msg in messages]

        # Run multiple security checks
        entropy_score = self._calculate_entropy(ciphertexts)
        key_diversity = self._analyze_key_diversity(key_indices)
        pattern_score = self._detect_patterns(ciphertexts)
        repetition_score = self._analyze_repetitions(ciphertexts)

        # Calculate overall security score (0-100)
        security_score = self._calculate_overall_score(
            entropy_score,
            key_diversity,
            pattern_score,
            repetition_score
        )

        # Determine risk level
        risk_level = self._determine_risk_level(security_score)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            entropy_score,
            key_diversity,
            pattern_score,
            repetition_score
        )

        analysis_result = {
            'security_score': round(security_score, 2),
            'risk_level': risk_level,
            'metrics': {
                'entropy': round(entropy_score, 2),
                'key_diversity': round(key_diversity, 2),
                'pattern_resistance': round(pattern_score, 2),
                'repetition_resistance': round(repetition_score, 2)
            },
            'key_usage': self._get_key_usage_stats(key_indices),
            'recommendations': recommendations,
            'total_messages': len(messages),
            'timestamp': datetime.now().isoformat()
        }

        # Store in history
        self.analysis_history.append(analysis_result)

        return analysis_result

    def _calculate_entropy(self, ciphertexts):
        """
        Calculate Shannon entropy of ciphertext.
        Higher entropy = better randomness
        """
        if not ciphertexts:
            return 0

        # Combine all ciphertexts
        combined = ''.join(ciphertexts)

        if not combined:
            return 0

        # Count character frequencies
        freq = Counter(combined)
        length = len(combined)

        # Calculate Shannon entropy
        entropy = 0
        for count in freq.values():
            p = count / length
            entropy -= p * math.log2(p)

        # Normalize to 0-100 scale (max entropy for printable ASCII ≈ 6.5)
        max_entropy = 6.5
        normalized = (entropy / max_entropy) * 100

        return min(normalized, 100)

    def _analyze_key_diversity(self, key_indices):
        """
        Analyze how well keys are distributed.
        Perfect rotation = 100, poor distribution = lower
        """
        if not key_indices:
            return 0

        # Count key usage
        key_counts = Counter(key_indices)

        # Calculate distribution uniformity
        total = len(key_indices)
        expected_per_key = total / 7  # 7 keys

        # Measure deviation from uniform distribution
        variance = sum((count - expected_per_key) ** 2 for count in key_counts.values()) / 7

        # Lower variance = better distribution
        max_variance = (total ** 2) / 7
        diversity_score = (1 - (variance / max_variance)) * 100

        return max(diversity_score, 0)

    def _detect_patterns(self, ciphertexts):
        """
        Detect repeated patterns in ciphertext.
        Fewer patterns = higher score
        """
        if len(ciphertexts) < 2:
            return 100

        # Look for repeated n-grams (substrings)
        pattern_count = 0

        for text in ciphertexts:
            # Check for repeated 3-character sequences
            for i in range(len(text) - 2):
                ngram = text[i:i + 3]
                if text.count(ngram) > 1:
                    pattern_count += 1

        # Normalize (fewer patterns = better)
        total_possible = sum(len(t) - 2 for t in ciphertexts if len(t) > 2)

        if total_possible == 0:
            return 100

        pattern_ratio = pattern_count / total_possible
        score = (1 - pattern_ratio) * 100

        return max(score, 0)

    def _analyze_repetitions(self, ciphertexts):
        """
        Check for exact ciphertext repetitions.
        Ideally, same plaintext → different ciphertext (due to key rotation)
        """
        if len(ciphertexts) < 2:
            return 100

        unique_count = len(set(ciphertexts))
        total_count = len(ciphertexts)

        uniqueness_ratio = unique_count / total_count
        score = uniqueness_ratio * 100

        return score

    def _calculate_overall_score(self, entropy, diversity, pattern, repetition):
        """
        Weighted combination of all metrics.
        """
        weights = {
            'entropy': 0.30,
            'diversity': 0.25,
            'pattern': 0.25,
            'repetition': 0.20
        }

        overall = (
                entropy * weights['entropy'] +
                diversity * weights['diversity'] +
                pattern * weights['pattern'] +
                repetition * weights['repetition']
        )

        return overall

    def _determine_risk_level(self, score):
        """
        Classify security risk based on score.
        """
        if score >= 80:
            return 'LOW'
        elif score >= 60:
            return 'MODERATE'
        elif score >= 40:
            return 'HIGH'
        else:
            return 'CRITICAL'

    def _generate_recommendations(self, entropy, diversity, pattern, repetition):
        """
        Generate actionable security recommendations.
        """
        recommendations = []

        if entropy < 70:
            recommendations.append({
                'issue': 'Low ciphertext entropy',
                'severity': 'HIGH',
                'suggestion': 'Enhance key complexity or increase key length'
            })

        if diversity < 60:
            recommendations.append({
                'issue': 'Uneven key distribution',
                'severity': 'MODERATE',
                'suggestion': 'Verify key rotation logic is functioning correctly'
            })

        if pattern < 65:
            recommendations.append({
                'issue': 'Detectable patterns in ciphertext',
                'severity': 'HIGH',
                'suggestion': 'Consider adding message padding or salting'
            })

        if repetition < 70:
            recommendations.append({
                'issue': 'Repeated ciphertexts detected',
                'severity': 'CRITICAL',
                'suggestion': 'Implement per-message nonce or timestamp-based variation'
            })

        if not recommendations:
            recommendations.append({
                'issue': 'None detected',
                'severity': 'INFO',
                'suggestion': 'Encryption appears robust. Continue monitoring.'
            })

        return recommendations

    def _get_key_usage_stats(self, key_indices):
        """
        Get detailed key usage statistics.
        """
        key_counts = Counter(key_indices)

        key_names = {
            0: 'K1',
            1: 'K2',
            2: 'K3',
            3: 'K1+K2',
            4: 'K2+K3',
            5: 'K1+K3',
            6: 'K1+K2+K3'
        }

        usage_stats = []
        for idx in range(7):
            count = key_counts.get(idx, 0)
            usage_stats.append({
                'key': key_names.get(idx, f'K{idx}'),
                'usage_count': count,
                'percentage': round((count / len(key_indices) * 100), 2) if key_indices else 0
            })

        return usage_stats

    def simulate_attack_scenarios(self, messages):
        """
        Simulate common cryptographic attacks to test resistance.
        """
        scenarios = {
            'frequency_analysis': self._simulate_frequency_attack(messages),
            'known_plaintext': self._simulate_known_plaintext_attack(messages),
            'ciphertext_only': self._simulate_ciphertext_only_attack(messages)
        }

        return scenarios

    def _simulate_frequency_attack(self, messages):
        """
        Simulate frequency analysis attack.
        """
        ciphertexts = [msg.get('encrypted_message', '') for msg in messages]
        combined = ''.join(ciphertexts)

        if not combined:
            return {'resistance': 100, 'note': 'No data to analyze'}

        # Analyze character frequency
        freq = Counter(combined)

        # Check if frequency distribution is uniform
        values = list(freq.values())
        avg = sum(values) / len(values)
        variance = sum((v - avg) ** 2 for v in values) / len(values)

        # Lower variance = more uniform = better resistance
        resistance = 100 - min((variance / avg) * 10, 100)

        return {
            'resistance': round(resistance, 2),
            'note': 'High resistance indicates frequency analysis is ineffective'
        }

    def _simulate_known_plaintext_attack(self, messages):
        """
        Simulate known-plaintext attack scenario.
        """
        # In real scenario, attacker has some plaintext-ciphertext pairs
        # Key rotation makes this attack difficult

        key_indices = [msg.get('key_index', 0) for msg in messages]
        unique_keys = len(set(key_indices))

        # More unique keys = harder attack
        resistance = (unique_keys / 7) * 100

        return {
            'resistance': round(resistance, 2),
            'note': f'Using {unique_keys}/7 different keys makes pattern matching difficult'
        }

    def _simulate_ciphertext_only_attack(self, messages):
        """
        Simulate ciphertext-only attack (hardest scenario).
        """
        # Attacker only has ciphertext, no plaintext
        # Success depends on ciphertext randomness

        ciphertexts = [msg.get('encrypted_message', '') for msg in messages]

        # High entropy = difficult to crack
        entropy = self._calculate_entropy(ciphertexts)

        return {
            'resistance': round(entropy, 2),
            'note': 'High entropy makes brute-force attacks computationally infeasible'
        }

    def generate_security_report(self, messages):
        """
        Generate comprehensive security analysis report.
        """
        analysis = self.analyze_encryption_strength(messages)
        attack_sim = self.simulate_attack_scenarios(messages)

        report = {
            'executive_summary': {
                'security_score': analysis['security_score'],
                'risk_level': analysis['risk_level'],
                'total_messages_analyzed': len(messages),
                'analysis_timestamp': datetime.now().isoformat()
            },
            'detailed_metrics': analysis['metrics'],
            'key_distribution': analysis['key_usage'],
            'attack_resistance': attack_sim,
            'recommendations': analysis['recommendations']
        }

        return report