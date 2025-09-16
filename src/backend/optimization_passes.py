class OptimizationPasses:
    def __init__(self, config):
        self.config = config
        self.passes = [
            self.gate_cancellation,
            self.constant_folding,
            self.dead_code_elimination,
            self.gate_commutation,
            self.rotation_merging
        ]
    
    def apply_all(self, quantum_plan):
        """Apply all optimization passes to the quantum plan"""
        optimized_plan = quantum_plan.copy()
        
        for pass_func in self.passes:
            optimized_plan = pass_func(optimized_plan)
        
        return optimized_plan
    
    def gate_cancellation(self, quantum_plan):
        """Cancel adjacent gates that are inverses of each other"""
        gate_sequence = quantum_plan['gate_sequence']
        i = 0
        
        while i < len(gate_sequence) - 1:
            gate1 = gate_sequence[i]
            gate2 = gate_sequence[i + 1]
            
            if self._are_inverse_gates(gate1, gate2):
                # Remove both gates
                gate_sequence.pop(i)
                gate_sequence.pop(i)
                # Don't increment i as we removed two elements
            else:
                i += 1
        
        return quantum_plan
    
    def constant_folding(self, quantum_plan):
        """Evaluate constant expressions at compile time"""
        # This would evaluate mathematical expressions involving constants
        # and replace them with their computed values
        
        return quantum_plan
    
    def dead_code_elimination(self, quantum_plan):
        """Remove code that doesn't affect the program output"""
        # This would remove:
        # - Gates on qubits that are never measured
        # - Unused classical operations
        # - Unreachable code
        
        return quantum_plan
    
    def gate_commutation(self, quantum_plan):
        """Commute gates to enable more optimizations"""
        # This would reorder gates that commute with each other
        # to enable more gate cancellations and other optimizations
        
        return quantum_plan
    
    def rotation_merging(self, quantum_plan):
        """Merge consecutive rotation gates"""
        # This would merge multiple rotation gates on the same qubit
        # into a single rotation gate
        
        return quantum_plan
    
    def _are_inverse_gates(self, gate1, gate2):
        """Check if two gates are inverses of each other"""
        inverses = {
            'x': 'x', 'y': 'y', 'z': 'z', 'h': 'h',
            's': 'sdg', 'sdg': 's', 't': 'tdg', 'tdg': 't',
            'rx': 'rx', 'ry': 'ry', 'rz': 'rz'  # These need parameter checking
        }
        
        if gate1['name'] != inverses.get(gate2['name']):
            return False
        
        # For parameterized gates, check if parameters sum to zero (for rotations)
        if gate1['name'] in ['rx', 'ry', 'rz']:
            if len(gate1['parameters']) != len(gate2['parameters']):
                return False
            
            # Check if parameters are negatives of each other
            for p1, p2 in zip(gate1['parameters'], gate2['parameters']):
                try:
                    if abs(float(p1) + float(p2)) > 1e-10:  # Not negatives
                        return False
                except (ValueError, TypeError):
                    return False
        
        # Check if they operate on the same qubits
        return gate1['qubits'] == gate2['qubits']