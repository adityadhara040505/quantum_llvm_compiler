from src.frontend.lexer import TokenType

class ASTNode:
    def __init__(self, node_type, children=None, value=None, line=None, column=None):
        self.node_type = node_type
        self.children = children if children is not None else []
        self.value = value
        self.line = line
        self.column = column
        
    def __str__(self, level=0):
        ret = "  " * level + f"{self.node_type}"
        if self.value:
            ret += f": {self.value}"
        ret += "\n"
        for child in self.children:
            if isinstance(child, ASTNode):
                ret += child.__str__(level + 1)
            else:
                ret += "  " * (level + 1) + f"{child}\n"
        return ret

class QuantumParser:
    def __init__(self):
        self.tokens = []
        self.current_token = None
        self.pos = 0
        
    def parse(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[0] if tokens else None
        
        return self.parse_program()
    
    def advance(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = None
    
    def expect(self, token_type, value=None):
        if (self.current_token and 
            self.current_token.type == token_type and 
            (value is None or self.current_token.value == value)):
            token = self.current_token
            self.advance()
            return token
        else:
            expected = f"{token_type.name}" + (f" '{value}'" if value else "")
            found = self.current_token.type.name if self.current_token else "EOF"
            raise SyntaxError(f"Expected {expected}, found {found}")
    
    def parse_program(self):
        """program : (include | declaration | statement)*"""
        children = []
        while self.current_token and self.current_token.type != TokenType.EOF:
            if self.current_token.value == 'include':
                children.append(self.parse_include())
            elif self.current_token.value in ['qubit', 'qreg', 'creg']:
                children.append(self.parse_declaration())
            elif self.current_token.value == 'gate':
                children.append(self.parse_gate_definition())
            else:
                children.append(self.parse_statement())
        
        return ASTNode('Program', children)
    
    def parse_include(self):
        """include : 'include' STRING"""
        self.expect(TokenType.KEYWORD, 'include')
        filename_token = self.expect(TokenType.STRING)
        return ASTNode('Include', value=filename_token.value[1:-1])
    
    def parse_declaration(self):
        """declaration : ('qubit' | 'qreg' | 'creg') IDENTIFIER ('[' NUMBER ']')?"""
        decl_type = self.current_token.value
        self.advance()
        
        name_token = self.expect(TokenType.IDENTIFIER)
        size = 1
        
        if self.current_token and self.current_token.value == '[':
            self.advance()  # Consume '['
            size_token = self.expect(TokenType.NUMBER)
            size = int(size_token.value)
            self.expect(TokenType.SEPARATOR, ']')
        
        return ASTNode('Declaration', value={'type': decl_type, 'name': name_token.value, 'size': size})
    
    def parse_gate_definition(self):
        """gate_definition : 'gate' IDENTIFIER parameters? qubit_list '{' gate_body '}'"""
        self.expect(TokenType.KEYWORD, 'gate')
        name_token = self.expect(TokenType.IDENTIFIER)
        
        parameters = []
        if self.current_token and self.current_token.value == '(':
            parameters = self.parse_parameters()
        
        qubits = self.parse_qubit_list()
        
        self.expect(TokenType.SEPARATOR, '{')
        body = self.parse_gate_body()
        self.expect(TokenType.SEPARATOR, '}')
        
        return ASTNode('GateDefinition', [
            ASTNode('Name', value=name_token.value),
            ASTNode('Parameters', children=parameters),
            ASTNode('Qubits', children=qubits),
            body
        ])
    
    def parse_statement(self):
        """statement : gate_application | measurement | control_flow | assignment"""
        # Simplified implementation - would need expansion
        if self.current_token.type == TokenType.GATE:
            return self.parse_gate_application()
        elif self.current_token.value == 'measure':
            return self.parse_measurement()
        else:
            # Handle other statement types
            raise NotImplementedError("Full statement parsing not implemented")
    
    def parse_gate_application(self):
        """gate_application : GATE parameters? qubit_list"""
        gate_name = self.current_token.value
        self.advance()
        
        parameters = []
        if self.current_token and self.current_token.value == '(':
            parameters = self.parse_parameters()
        
        qubits = self.parse_qubit_list()
        
        return ASTNode('GateApplication', [
            ASTNode('GateName', value=gate_name),
            ASTNode('Parameters', children=parameters),
            ASTNode('Qubits', children=qubits)
        ])
    
    # Additional parsing methods would be implemented here