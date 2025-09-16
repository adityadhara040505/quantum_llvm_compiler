import networkx as nx

class EntanglementTracker:
    def __init__(self):
        self.entanglement_graph = nx.Graph()
        self.entanglement_strength = {}
    
    def update_entanglement(self, gate_op):
        """Update entanglement information based on a gate operation"""
        qubits = gate_op['qubits']
        
        if len(qubits) > 1:  # Multi-qubit gate
            for i in range(len(qubits)):
                for j in range(i + 1, len(qubits)):
                    q1, q2 = qubits[i], qubits[j]
                    
                    # Add edge to graph
                    if not self.entanglement_graph.has_edge(q1, q2):
                        self.entanglement_graph.add_edge(q1, q2, weight=0)
                    
                    # Update entanglement strength
                    current_weight = self.entanglement_graph[q1][q2]['weight']
                    new_weight = current_weight + self._get_entanglement_strength(gate_op)
                    self.entanglement_graph[q1][q2]['weight'] = new_weight
    
    def _get_entanglement_strength(self, gate_op):
        """Get the entanglement strength of a gate operation"""
        # Different gates create different amounts of entanglement
        entanglement_strengths = {
            'cx': 1.0, 'cz': 1.0, 'swap': 0.8,
            'ccx': 0.6, 'cswap': 0.6
        }
        
        return entanglement_strengths.get(gate_op['name'], 0.5)
    
    def get_entangled_qubits(self, qubit):
        """Get all qubits entangled with the given qubit"""
        if qubit in self.entanglement_graph:
            return list(self.entanglement_graph.neighbors(qubit))
        return []
    
    def get_entanglement_strength(self, q1, q2):
        """Get the entanglement strength between two qubits"""
        if self.entanglement_graph.has_edge(q1, q2):
            return self.entanglement_graph[q1][q2]['weight']
        return 0.0
    
    def suggest_optimizations(self):
        """Suggest optimizations based on entanglement patterns"""
        suggestions = []
        
        # Find highly entangled qubit pairs that should be placed close together
        for edge in self.entanglement_graph.edges(data=True):
            q1, q2, data = edge
            if data['weight'] > 2.0:  # Highly entangled
                suggestions.append({
                    'type': 'placement',
                    'qubits': [q1, q2],
                    'strength': data['weight'],
                    'message': f"Qubits {q1} and {q2} are highly entangled and should be placed close together"
                })
        
        return suggestions