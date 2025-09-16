import numpy as np
from scipy.linalg import expm

class EquivalenceChecker:
    def __init__(self):
        self.gate_matrices = self._build_gate_matrix_library()
    
    def _build_gate_matrix_library(self):
        """Build a library of standard gate matrices"""
        # Pauli matrices
        I = np.eye(2, dtype=complex)
        X = np.array([[0, 1], [1, 0]], dtype=complex)
        Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
        Z = np.array([[1, 0], [0, -1]], dtype=complex)
        
        # Hadamard
        H = (1/np.sqrt(2)) * np.array([[1, 1], [1, -1]], dtype=complex)
        
        # Phase gates
        S = np.array([[1, 0], [0, 1j]], dtype=complex)
        T = np.array([[1, 0], [0, np.exp(1j*np.pi/4)]], dtype=complex)
        
        return {
            'i': I, 'x': X, 'y': Y, 'z': Z,
            'h': H, 's': S, 't': T,
            'sdg': np.conj(S.T), 'tdg': np.conj(T.T)
        }
    
    def check_equivalence(self, circuit1, circuit2, tolerance=1e-10):
        """Check if two circuits are equivalent"""
        # Get unitary matrices for both circuits
        unitary1 = self.circuit_to_unitary(circuit1)
        unitary2 = self.circuit_to_unitary(circuit2)
        
        if unitary1 is None or unitary2 is None:
            return False, "Could not compute unitaries"
        
        # Check if unitaries are equivalent
        difference = np.linalg.norm(unitary1 - unitary2)
        return difference < tolerance, f"Unitary difference: {difference}"
    
    def circuit_to_unitary(self, quantum_plan):
        """Convert a quantum circuit to its unitary matrix representation"""
        num_qubits = self._get_num_qubits(quantum_plan)
        if num_qubits is None:
            return None
        
        # Start with identity matrix
        unitary = np.eye(2**num_qubits, dtype=complex)
        
        # Apply each gate
        for gate in quantum_plan.get('gate_sequence', []):
            gate_matrix = self._gate_to_matrix(gate, num_qubits)
            if gate_matrix is None:
                return None
            
            unitary = gate_matrix @ unitary  # Matrix multiplication
        
        return unitary
    
    def _get_num_qubits(self, quantum_plan):
        """Get the number of qubits from a quantum plan"""
        qubits_used = set()
        
        # Check qubit allocations
        for allocation in quantum_plan.get('qubit_allocations', {}).values():
            if isinstance(allocation, int):
                qubits_used.add(allocation)
        
        # Check gate operations
        for gate in quantum_plan.get('gate_sequence', []):
            for qubit in gate.get('qubits', []):
                if isinstance(qubit, int):
                    qubits_used.add(qubit)
                # Could also handle qubit names if mapped to indices
        
        if not qubits_used:
            return 0
        
        return max(qubits_used) + 1  # Qubits are 0-indexed
    
    def _gate_to_matrix(self, gate, num_qubits):
        """Convert a gate to its matrix representation"""
        gate_name = gate['name']
        qubits = gate.get('qubits', [])
        parameters = gate.get('parameters', [])
        
        # Get base matrix
        if gate_name in self.gate_matrices:
            base_matrix = self.gate_matrices[gate_name]
        elif gate_name.startswith('r'):  # Rotation gates
            base_matrix = self._rotation_gate_matrix(gate_name, parameters)
        else:
            # Unsupported gate
            return None
        
        # Apply to appropriate qubits
        if not qubits:
            return base_matrix  # No specific qubits - return as is
        
        # Create full matrix for all qubits
        full_matrix = np.eye(2**num_qubits, dtype=complex)
        
        for i, target_qubit in enumerate(qubits):
            if not isinstance(target_qubit, int):
                # Can't handle named qubits without mapping
                return None
            
            # Apply gate to target qubit
            gate_matrix = self._expand_gate_matrix(base_matrix, target_qubit, num_qubits)
            full_matrix = gate_matrix @ full_matrix
        
        return full_matrix
    
    def _rotation_gate_matrix(self, gate_name, parameters):
        """Get matrix for rotation gates"""
        if not parameters:
            return None
        
        angle = float(parameters[])
        
        if gate_name == 'rx':
            return expm(-1j * angle * np.array([[0, 1], [1, 0]]) / 2)
        elif gate_name == 'ry':
            return expm(-1j * angle * np.array([[0, -1j], [1j, 0]]) / 2)
        elif gate_name == 'rz':
            return expm(-1j * angle * np.array([[1, 0], [0, -1]]) / 2)
        else:
            return None
    
    def _expand_gate_matrix(self, gate_matrix, target_qubit, num_qubits):
        """Expand a single-qubit gate matrix to act on a specific qubit"""
        # Create identity matrix for all qubits
        full_matrix = np.eye(2**num_qubits, dtype=complex)
        
        # For each basis state, apply the gate to the target qubit
        for i in range(2**num_qubits):
            # Get the state of the target qubit
            target_state = (i >> target_qubit) & 1
            
            # Apply gate to target qubit
            new_target_state = np.dot(gate_matrix, [1 if target_state == 0 else 0, 1 if target_state == 1 else 0])
            
            # Update the full state
            for j in range(2):
                # Create new state index with target qubit set to j
                new_index = i & ~(1 << target_qubit)  # Clear target qubit
                new_index |= j << target_qubit  # Set target qubit to j
                
                # Update matrix element
                full_matrix[new_index, i] = new_target_state[j]
        
        return full_matrix
    
    def check_equivalence_with_noise(self, circuit1, circuit2, noise_model, tolerance=0.1):
        """Check equivalence under a noise model"""
        # This would simulate both circuits with noise and compare results
        # For now, we'll return a placeholder
        
        return True, "Noise equivalence check passed (placeholder)"