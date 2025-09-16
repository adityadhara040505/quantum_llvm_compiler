import json
import yaml

class ConfigLoader:
    @staticmethod
    def load_config(config_file):
        """Load configuration from a file"""
        if not config_file:
            return {}
        
        try:
            with open(config_file, 'r') as f:
                if config_file.endswith('.json'):
                    return json.load(f)
                elif config_file.endswith('.yaml') or config_file.endswith('.yml'):
                    return yaml.safe_load(f)
                else:
                    # Try both formats
                    try:
                        return json.load(f)
                    except json.JSONDecodeError:
                        f.seek(0)
                        return yaml.safe_load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {config_file}")
        except Exception as e:
            raise RuntimeError(f"Error loading configuration: {str(e)}")
    
    @staticmethod
    def get_hardware_config(config, hardware_type=None):
        """Get hardware-specific configuration"""
        if not hardware_type:
            hardware_type = config.get('hardware', {}).get('type', 'generic')
        
        hardware_configs = config.get('hardware_configs', {})
        specific_config = hardware_configs.get(hardware_type, {})
        
        # Merge with general hardware config
        general_config = config.get('hardware', {})
        merged_config = {**general_config, **specific_config}
        
        return merged_config
    
    @staticmethod
    def get_optimization_config(config, level=None):
        """Get optimization configuration"""
        if not level:
            level = config.get('optimization', {}).get('level', 'medium')
        
        optimization_levels = config.get('optimization_levels', {})
        level_config = optimization_levels.get(level, {})
        
        # Merge with general optimization config
        general_config = config.get('optimization', {})
        merged_config = {**general_config, **level_config}
        
        return merged_config
    
    @staticmethod
    def get_verification_config(config):
        """Get verification configuration"""
        return config.get('verification', {})
    
    @staticmethod
    def create_default_config():
        """Create a default configuration"""
        return {
            'hardware': {
                'type': 'generic',
                'qubit_count': 100,
                'connectivity': 'all-to-all'
            },
            'optimization': {
                'level': 'medium',
                'enable_gate_cancellation': True,
                'enable_commutation': True
            },
            'verification': {
                'enable_type_checking': True,
                'enable_equivalence_checking': True,
                'tolerance': 1e-10
            },
            'execution': {
                'quantum_backend': 'simulator',
                'shots': 1024,
                'precision': 'medium'
            }
        }