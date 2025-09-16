class TypeChecker:
    def __init__(self):
        self.type_environment = {}
        self.errors = []
    
    def check_types(self, ast):
        """Check types in the AST"""
        self.errors = []
        self.type_environment = self._build_initial_environment()
        
        self._check_node_types(ast)
        
        return self.errors
    
    def _build_initial_environment(self):
        """Build the initial type environment"""
        # Standard quantum types
        return {
            'qubit': {'type': 'quantum', 'size': 1},
            'qreg': {'type': 'quantum', 'size': 'dynamic'},
            'creg': {'type': 'classical', 'size': 'dynamic'},
            'int': {'type': 'classical', 'size': 32},
            'float': {'type': 'classical', 'size': 64},
            'bool': {'type': 'classical', 'size': 1}
        }
    
    def _check_node_types(self, node):
        """Recursively check types in the AST"""
        if node.node_type == 'Declaration':
            self._check_declaration_types(node)
        elif node.node_type == 'GateApplication':
            self._check_gate_application_types(node)
        elif node.node_type == 'Measurement':
            self._check_measurement_types(node)
        
        # Recursively check children
        for child in node.children:
            if isinstance(child, ASTNode):
                self._check_node_types(child)
    
    def _check_declaration_types(self, node):
        """Check types in declaration nodes"""
        decl_info = node.value
        symbol_name = decl_info['name']
        symbol_type = decl_info['type']
        
        # Add to type environment
        self.type_environment[symbol_name] = {
            'type': symbol_type,
            'size': decl_info.get('size', 1),
            'line': node.line,
            'column': node.column
        }
    
    def _check_gate_application_types(self, node):
        """Check types in gate application nodes"""
        gate_name = None
        parameters = []
        qubits = []
        
        for child in node.children:
            if child.node_type == 'GateName':
                gate_name = child.value
            elif child.node_type == 'Parameters':
                parameters = child.children
            elif child.node_type == 'Qubits':
                qubits = child.children
        
        # Check that qubits are quantum types
        for qubit_ref in qubits:
            if qubit_ref in self.type_environment:
                qubit_type = self.type_environment[qubit_ref]['type']
                if qubit_type != 'quantum':
                    self.errors.append(f"Type error: {qubit_ref} is not a quantum type (line {node.line})")
        
        # Check parameter types
        for param in parameters:
            self._check_expression_type(param, ['int', 'float'])
    
    def _check_measurement_types(self, node):
        """Check types in measurement nodes"""
        measurement_info = node.value
        qubit = measurement_info['qubit']
        creg = measurement_info['classical_reg']
        
        # Check that qubit is quantum type
        if qubit in self.type_environment:
            qubit_type = self.type_environment[qubit]['type']
            if qubit_type != 'quantum':
                self.errors.append(f"Type error: {qubit} is not a quantum type (line {node.line})")
        
        # Check that classical register is classical type
        if creg in self.type_environment:
            creg_type = self.type_environment[creg]['type']
            if creg_type != 'classical':
                self.errors.append(f"Type error: {creg} is not a classical type (line {node.line})")
    
    def _check_expression_type(self, expression, expected_types):
        """Check the type of an expression"""
        # This would implement type checking for expressions
        # For now, we'll just check if it's a number or variable reference
        
        if isinstance(expression, str):
            # Variable reference
            if expression in self.type_environment:
                actual_type = self.type_environment[expression]['type']
                if actual_type not in expected_types:
                    self.errors.append(f"Type error: {expression} has type {actual_type}, expected {expected_types}")
            else:
                # Might be a numeric literal
                try:
                    float(expression)
                except ValueError:
                    self.errors.append(f"Type error: {expression} is not a recognized variable or number")
        
        elif isinstance(expression, (int, float)):
            # Numeric literal - always compatible with numeric types
            pass
        
        # TODO: Handle more complex expressions
    
    def get_type_environment(self):
        """Get the current type environment"""
        return self.type_environment.copy()