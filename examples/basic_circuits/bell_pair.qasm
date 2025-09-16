# Create the bell_pair.qasm file
cat > examples/basic_circuits/bell_pair.qasm << 'EOF'
// Bell pair circuit
qubit q0
qubit q1

h q0
cx q0, q1

measure q0 -> cr0
measure q1 -> cr1
EOF