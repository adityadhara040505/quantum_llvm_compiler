class CompilationError(Exception):
    """Base class for compilation errors"""
    def __init__(self, message, line=None, column=None, context=None):
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column
        self.context = context
    
    def __str__(self):
        location = ""
        if self.line is not None:
            location = f" at line {self.line}"
            if self.column is not None:
                location += f", column {self.column}"
        
        context = ""
        if self.context:
            context = f"\nContext: {self.context}"
        
        return f"CompilationError{location}: {self.message}{context}"

class LexerError(CompilationError):
    """Error during lexical analysis"""
    pass

class ParserError(CompilationError):
    """Error during parsing"""
    pass

class SemanticError(CompilationError):
    """Error during semantic analysis"""
    pass

class OptimizationError(CompilationError):
    """Error during optimization"""
    pass

class CodeGenerationError(CompilationError):
    """Error during code generation"""
    pass

class ErrorHandler:
    def __init__(self, logger):
        self.logger = logger
        self.error_count = 0
        self.warning_count = 0
    
    def handle_error(self, error, fatal=False):
        """Handle a compilation error"""
        self.error_count += 1
        
        error_msg = str(error)
        self.logger.error(error_msg)
        
        if fatal:
            raise error
        
        return False  # Continue compilation if not fatal
    
    def handle_warning(self, message, line=None, column=None):
        """Handle a compilation warning"""
        self.warning_count += 1
        
        location = ""
        if line is not None:
            location = f" at line {line}"
            if column is not None:
                location += f", column {column}"
        
        warning_msg = f"Warning{location}: {message}"
        self.logger.warning(warning_msg)
    
    def get_stats(self):
        """Get error and warning statistics"""
        return {
            'errors': self.error_count,
            'warnings': self.warning_count
        }
    
    def reset(self):
        """Reset error counts"""
        self.error_count = 0
        self.warning_count = 0
    
    def format_error_with_context(self, source_code, error):
        """Format an error with context from source code"""
        if not error.line or not source_code:
            return str(error)
        
        lines = source_code.split('\n')
        if error.line > len(lines):
            return str(error)
        
        error_line = lines[error.line - 1]
        
        # Create context string
        context = f"\n{error_line}"
        
        if error.column:
            # Add pointer to error column
            pointer = ' ' * (error.column - 1) + '^'
            context += f"\n{pointer}"
        
        # Add surrounding lines for context
        start_line = max(1, error.line - 2)
        end_line = min(len(lines), error.line + 2)
        
        for i in range(start_line, end_line + 1):
            if i != error.line:
                prefix = "    "
            else:
                prefix = ">>> "
            
            context += f"\n{prefix}{i:4d}: {lines[i-1]}"
        
        return f"{error}{context}"