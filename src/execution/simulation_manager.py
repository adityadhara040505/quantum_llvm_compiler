from qiskit import QuantumCircuit, Aer, execute
import numpy as np

class SimulationManager:
    def __init__(self, config):
        self.config = config
        self.backend = Aer.get_backend('qasm_simulator')
        self.simulation_results = {}
    
    def simulate(self, quantum_plan, shots=1024):
        """Simulate the quantum computation"""
        # Convert quantum plan to Qiskit circuit
        qc = self._quantum_plan_to_circuit(quantum_plan)
        
        # Execute simulation
        job = execute(qc, self.backend, shots=shots)
        result = job.result()
        
        # Process results
        counts = result.get_counts(qc)
        self.simulation_results = {
            'counts': counts,
            'shots': shots,
            'circuit': qc
        }
        
        return self.simulation_results
    
    def _quantum_plan_to_circuit(self, quantum_plan):
        """Convert quantum plan to Qiskit QuantumCircuit"""
        # Determine number of qubits needed
        num_qubits = self._get_num_qubits(quantum_plan)
        num_classical = self._get_num_classical_registers(quantum_plan)
        
        # Create circuit
        qc = QuantumCircuit(num_qubits, num_classical)
        
        # Apply gates
        qubit_map = self._create_qubit_mapping(quantum_plan)
        
        for gate in quantum_plan.get('gate_sequence', []):
            self._apply_gate_to_circuit(qc, gate, qubit_map)
        
        # Add measurements
        for measurement in quantum_plan.get('measurements', []):
            self._add_measurement_to_circuit(qc, measurement, qubit_map)
        
        return qc
    
    def _get_num_qubits(self, quantum_plan):
        """Get the number of qubits needed"""
        max_qubit = 0
        for allocation in quantum_plan.get('qubit_allocations', {}).values():
            if isinstance(allocation, int):
                max_qubit = max(max_qubit, allocation)
            # Handle other allocation formats if needed
        
        return max_qubit + 1  # Qubits are 0-indexed
    
    def _get_num_classical_registers(self, quantum_plan):
        """Get the number of classical registers needed"""
        return len(quantum_plan.get('classical_registers', {}))
    
    def _create_qubit_mapping(self, quantum_plan):
        """Create mapping from logical to physical qubit indices"""
        qubit_map = {}
        for logical_id, physical_id in quantum_plan.get('qubit_allocations', {}).items():
            qubit_map[logical_id] = physical_id
        
        return qubit_map
    
    def _apply_gate_to_circuit(self, qc, gate, qubit_map):
        """Apply a gate to the Qiskit circuit"""
        gate_name = gate['name']
        logical_qubits = gate.get('logical_qubits', [])
        physical_qubits = [qubit_map.get(q, q) for q in logical_qubits]
        parameters = gate.get('parameters', [])
        
        # Map gate names to Qiskit methods
        gate_methods = {
            'h': qc.h,
            'x': qc.x,
            'y': qc.y,
            'z': qc.z,
            's': qc.s,
            't': qc.t,
            'sdg': qc.sdg,
            'tdg': qc.tdg,
            'cx': qc.cx,
            'cz': qc.cz,
            'rx': qc.rx,
            'ry': qc.ry,
            'rz': qc.rz
        }
        
        if gate_name in gate_methods:
            method = gate_methods[gate_name]
            if parameters:
                # Parameterized gates
                param = float(parameters[0])
                method(param, physical_qubits[0])
            else:
                # Non-parameterized gates
                if len(physical_qubits) == 1:
                    method(physical_qubits[0])
                else:
                    method(physical_qubits[0], physical_qubits[1])
        else:
            # Unsupported gate - add as custom gate or raise error
            raise ValueError(f"Unsupported gate: {gate_name}")
    
    def _add_measurement_to_circuit(self, qc, measurement, qubit_map):
        """Add measurement to the Qiskit circuit"""
        logical_qubit = measurement['qubit']
        classical_reg = measurement['classical_reg']
        
        physical_qubit = qubit_map.get(logical_qubit, logical_qubit)
        
        # For simplicity, map classical register to qubit index
        # In a real implementation, you'd need proper classical register mapping
        qc.measure(physical_qubit, physical_qubit)
    
    def get_statevector(self):
        """Get the statevector from simulation"""
        if 'circuit' not in self.simulation_results:
            return None
        
        # Run statevector simulation
        backend = Aer.get_backend('statevector_simulator')
        job = execute(self.simulation_results['circuit'], backend)
        result = job.result()
        
        return result.get_statevector()
    
    def get_expectation_value(self, observable):
        """Calculate expectation value of an observable"""
        statevector = self.get_statevector()
        if statevector is None:
            return None
        
        # Calculate expectation value
        # This is a simplified implementation
        return np.vdot(statevector, observable @ statevector).real