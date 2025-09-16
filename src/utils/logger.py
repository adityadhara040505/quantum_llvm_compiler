import logging
import sys
from datetime import datetime

def setup_logger(verbose=False, log_file=None):
    """Setup and configure the logger"""
    logger = logging.getLogger('quantum_compiler')
    
    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Set level
    if verbose:
        logger.setLevel(logging.DEBUG)
    else:
        logger.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

class CompilationLogger:
    def __init__(self, verbose=False):
        self.logger = setup_logger(verbose)
        self.compilation_steps = []
        self.start_time = datetime.now()
    
    def log_step(self, step_name, message, level='info'):
        """Log a compilation step"""
        timestamp = datetime.now()
        elapsed = (timestamp - self.start_time).total_seconds()
        
        log_entry = {
            'step': step_name,
            'message': message,
            'level': level,
            'timestamp': timestamp,
            'elapsed_seconds': elapsed
        }
        
        self.compilation_steps.append(log_entry)
        
        # Also log to the standard logger
        log_method = getattr(self.logger, level, self.logger.info)
        log_method(f"[{step_name}] {message} (elapsed: {elapsed:.3f}s)")
    
    def get_summary(self):
        """Get a summary of the compilation process"""
        total_time = (datetime.now() - self.start_time).total_seconds()
        
        summary = {
            'total_time_seconds': total_time,
            'step_count': len(self.compilation_steps),
            'steps': self.compilation_steps,
            'error_count': len([s for s in self.compilation_steps if s['level'] == 'error']),
            'warning_count': len([s for s in self.compilation_steps if s['level'] == 'warning'])
        }
        
        return summary
    
    def export_log(self, filename):
        """Export the log to a file"""
        import json
        
        log_data = {
            'start_time': self.start_time.isoformat(),
            'end_time': datetime.now().isoformat(),
            'steps': self.compilation_steps,
            'summary': self.get_summary()
        }
        
        with open(filename, 'w') as f:
            json.dump(log_data, f, indent=2, default=str)