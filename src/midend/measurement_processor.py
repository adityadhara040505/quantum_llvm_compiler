class MeasurementProcessor:
    def __init__(self):
        self.measurements = []
        self.classical_registers = {}
    
    def process_measurements(self, ast, quantum_plan):
        """Process measurement operations in the AST"""
        self._extract_measurements(ast)
        self._allocate_classical_registers()
        self._add_to_quantum_plan(quantum_plan)
    
    def _extract_measurements(self, node):
        """Extract measurement operations from the AST"""
        if node.node_type == 'Measurement':
            self.measurements.append({
                'qubit': node.value['qubit'],
                'classical_reg': node.value['classical_reg'],
                'line': node.line,
                'column': node.column
            })
        
        # Recursively process children
        for child in node.children:
            if isinstance(child, ASTNode):
                self._extract_measurements(child)
    
    def _allocate_classical_registers(self):
        """Allocate classical registers for measurement results"""
        for measurement in self.measurements:
            creg = measurement['classical_reg']
            if creg not in self.classical_registers:
                self.classical_registers[creg] = {
                    'size': 1,
                    'measurements': []
                }
            self.classical_registers[creg]['measurements'].append(measurement)
    
    def _add_to_quantum_plan(self, quantum_plan):
        """Add measurements to the quantum plan"""
        quantum_plan['measurements'] = self.measurements
        quantum_plan['classical_registers'] = self.classical_registers
    
    def optimize_measurements(self, quantum_plan):
        """Optimize measurement operations"""
        # Group measurements that can be performed together
        # Delay measurements when possible to allow for more optimizations
        
        measurements = quantum_plan.get('measurements', [])
        
        # Simple optimization: move measurements to the end when possible
        # This allows more gate optimizations before measurement
        
        # Find the last gate operation on each qubit
        last_gate_operations = {}
        for i, op in enumerate(quantum_plan['gate_sequence']):
            for qubit in op['qubits']:
                last_gate_operations[qubit] = i
        
        # Move measurements to after the last gate on their qubit
        for measurement in measurements:
            qubit = measurement['qubit']
            if qubit in last_gate_operations:
                # This measurement could potentially be moved later
                pass