class QuantumPlanner:
    def __init__(self, config):
        self.config = config
        self.qubit_allocations = {}
        self.entanglement_graph = {}
        self.gate_sequence = []
    
    def create_plan(self, ast):
        """Create a quantum execution plan from the AST"""
        plan = {
            'qubit_allocations': {},
            'gate_sequence': [],
            'measurements': [],
            'classical_operations': []
        }
        
        self._process_ast(ast, plan)
        self._optimize_plan(plan)
        
        return plan
    
    def _process_ast(self, ast, plan):
        """Process AST nodes and build the quantum plan"""
        for child in ast.children:
            if child.node_type == 'Declaration':
                self._process_declaration(child, plan)
            elif child.node_type == 'GateApplication':
                self._process_gate_application(child, plan)
            elif child.node_type == 'Measurement':
                self._process_measurement(child, plan)
            # Handle other node types
    
    def _process_declaration(self, node, plan):
        decl_info = node.value
        if decl_info['type'] in ['qubit', 'qreg']:
            # Allocate qubits
            for i in range(decl_info['size']):
                qubit_id = f"{decl_info['name']}_{i}" if decl_info['size'] > 1 else decl_info['name']
                physical_qubit = self._allocate_physical_qubit(qubit_id)
                plan['qubit_allocations'][qubit_id] = physical_qubit
                self.qubit_allocations[qubit_id] = physical_qubit
    
    def _process_gate_application(self, node, plan):
        gate_name = None
        parameters = []
        qubits = []
        
        for child in node.children:
            if child.node_type == 'GateName':
                gate_name = child.value
            elif child.node_type == 'Parameters':
                parameters = [c.value for c in child.children]
            elif child.node_type == 'Qubits':
                qubits = [c.value for c in child.children]
        
        # Map to physical qubits
        physical_qubits = [self.qubit_allocations[q] for q in qubits]
        
        # Add to gate sequence
        gate_op = {
            'type': 'gate',
            'name': gate_name,
            'parameters': parameters,
            'qubits': physical_qubits,
            'logical_qubits': qubits
        }
        
        plan['gate_sequence'].append(gate_op)
        self._update_entanglement_graph(gate_op)
    
    def _allocate_physical_qubit(self, logical_id):
        """Allocate a physical qubit based on hardware constraints"""
        # Simplified implementation - would consider hardware topology, error rates, etc.
        hardware_info = self.config.get('hardware', {})
        qubit_count = hardware_info.get('qubit_count', 100)
        
        # Find an available physical qubit
        allocated = set(self.qubit_allocations.values())
        for i in range(qubit_count):
            if i not in allocated:
                return i
        
        raise RuntimeError(f"No available physical qubits for {logical_id}")
    
    def _update_entanglement_graph(self, gate_op):
        """Update the entanglement graph based on multi-qubit gates"""
        if len(gate_op['qubits']) > 1:  # Multi-qubit gate creates entanglement
            for i in range(len(gate_op['qubits'])):
                for j in range(i + 1, len(gate_op['qubits'])):
                    q1, q2 = gate_op['qubits'][i], gate_op['qubits'][j]
                    if q1 not in self.entanglement_graph:
                        self.entanglement_graph[q1] = set()
                    if q2 not in self.entanglement_graph:
                        self.entanglement_graph[q2] = set()
                    
                    self.entanglement_graph[q1].add(q2)
                    self.entanglement_graph[q2].add(q1)
    
    def _optimize_plan(self, plan):
        """Apply various optimizations to the quantum plan"""
        self._apply_gate_cancellation(plan)
        self._apply_commutation_rules(plan)
        self._schedule_noise_aware(plan)
    
    def _apply_gate_cancellation(self, plan):
        """Cancel adjacent gates that are inverses of each other"""
        i = 0
        while i < len(plan['gate_sequence']) - 1:
            gate1 = plan['gate_sequence'][i]
            gate2 = plan['gate_sequence'][i + 1]
            
            if (self._are_inverse_gates(gate1, gate2) and 
                gate1['qubits'] == gate2['qubits']):
                # Remove both gates
                plan['gate_sequence'].pop(i)
                plan['gate_sequence'].pop(i)
                # Don't increment i as we removed two elements
            else:
                i += 1
    
    def _are_inverse_gates(self, gate1, gate2):
        """Check if two gates are inverses of each other"""
        # Simplified implementation
        inverses = {
            'h': 'h',      # H is self-inverse
            'x': 'x',      # X is self-inverse
            'y': 'y',      # Y is self-inverse
            'z': 'z',      # Z is self-inverse
            's': 'sdg',    # S and S-dagger are inverses
            'sdg': 's',
            't': 'tdg',    # T and T-dagger are inverses
            'tdg': 't'
        }
        
        return (gate1['name'] == inverses.get(gate2['name']) and 
                gate1['parameters'] == gate2['parameters'])
    
    def _schedule_noise_aware(self, plan):
        """Schedule gates considering hardware noise characteristics"""
        hardware_info = self.config.get('hardware', {})
        error_rates = hardware_info.get('error_rates', {})
        coherence_times = hardware_info.get('coherence_times', {})
        
        # Simplified noise-aware scheduling
        # In a real implementation, this would consider:
        # 1. Qubit-specific error rates
        # 2. Gate-specific error rates
        # 3. Coherence times
        # 4. Entanglement patterns
        
        # For now, we'll just sort gates to minimize qubit state changes
        # This is a placeholder for a more sophisticated algorithm
        
        # Group gates by qubits to minimize context switching
        qubit_groups = {}
        for i, gate in enumerate(plan['gate_sequence']):
            for qubit in gate['qubits']:
                if qubit not in qubit_groups:
                    qubit_groups[qubit] = []
                qubit_groups[qubit].append((i, gate))
        
        # This is a simplified approach - a real implementation would
        # use more sophisticated scheduling algorithms