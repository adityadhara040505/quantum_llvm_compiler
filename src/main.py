#!/usr/bin/env python3

import argparse
from src.frontend.lexer import QuantumLexer
from src.frontend.parser import QuantumParser
from src.frontend.ast_generator import ASTGenerator
from src.midend.quantum_plan import QuantumPlanner
from src.backend.llvm_ir_generator import LLVMIRGenerator
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger

def main():
    parser = argparse.ArgumentParser(description="Quantum Assisted IR Generation using LLVM")
    parser.add_argument("input_file", help="Input quantum source file")
    parser.add_argument("-o", "--output", help="Output LLVM IR file")
    parser.add_argument("-c", "--config", help="Configuration file")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logger
    logger = setup_logger(args.verbose)
    
    # Load configuration
    config = ConfigLoader.load_config(args.config) if args.config else {}
    
    try:
        # Frontend: Lexing and Parsing
        logger.info("Starting frontend processing...")
        lexer = QuantumLexer()
        tokens = lexer.tokenize_file(args.input_file)
        
        parser = QuantumParser()
        parse_tree = parser.parse(tokens)
        
        ast_gen = ASTGenerator()
        ast = ast_gen.generate(parse_tree)
        
        # Midend: Quantum Planning
        logger.info("Starting quantum planning...")
        planner = QuantumPlanner(config)
        quantum_plan = planner.create_plan(ast)
        
        # Backend: LLVM IR Generation
        logger.info("Generating LLVM IR...")
        ir_generator = LLVMIRGenerator(config)
        llvm_ir = ir_generator.generate(quantum_plan)
        
        # Output
        if args.output:
            with open(args.output, 'w') as f:
                f.write(str(llvm_ir))
            logger.info(f"LLVM IR written to {args.output}")
        else:
            print(llvm_ir)
            
    except Exception as e:
        logger.error(f"Compilation failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()