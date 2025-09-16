class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = {}
        self.errors = []
    
    def analyze(self, ast):
        """Perform semantic analysis on the AST"""
        self.errors = []
        self._build_symbol_table(ast)
        self._check_references(ast)
        self._validate_types(ast)
        
        return self.errors
    
    def _build_symbol_table(self, node):
        """Build a symbol table from the AST"""
        if node.node_type == 'Declaration':
            decl_info = node.value
            symbol_name = decl_info['name']
            
            if symbol_name in self.symbol_table:
                self.errors.append(f"Duplicate declaration: {symbol_name}")
            else:
                self.symbol_table[symbol_name] = {
                    'type': decl_info['type'],
                    'size': decl_info.get('size', 1),
                    'line': node.line,
                    'column': node.column
                }
        
        # Recursively process children
        for child in node.children:
            if isinstance(child, ASTNode):
                self._build_symbol_table(child)
    
    def _check_references(self, node):
        """Check that all references are to declared symbols"""
        if node.node_type == 'GateApplication':
            for child in node.children:
                if child.node_type == 'Qubits':
                    for qubit_ref in child.children:
                        if qubit_ref not in self.symbol_table:
                            self.errors.append(f"Undeclared qubit: {qubit_ref}")
        
        # Recursively process children
        for child in node.children:
            if isinstance(child, ASTNode):
                self._check_references(child)
    
    def _validate_types(self, node):
        """Validate that operations have compatible types"""
        # This would check things like:
        # - Gate parameters are numeric
        # - Measurement results are assigned to classical registers
        # - Control flow conditions are boolean
        pass