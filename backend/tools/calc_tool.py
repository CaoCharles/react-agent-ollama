"""
Calculator Tool
數學計算工具
"""
import math
import re
from typing import Any, Dict, List

from tools.base import BaseTool


class CalculatorTool(BaseTool):
    """
    Calculator tool for mathematical expressions
    
    Supports:
    - Basic operations: +, -, *, /, %, **
    - Functions: sqrt, sin, cos, tan, log, log10, abs, round, ceil, floor
    - Constants: pi, e
    """
    
    @property
    def name(self) -> str:
        return "calc"
    
    @property
    def description(self) -> str:
        return "執行數學計算，支援基礎運算與科學函數"
    
    @property
    def usage(self) -> str:
        return "calc[數學表達式]"
    
    @property
    def examples(self) -> List[str]:
        return [
            "calc[1050 * 4.52]",
            "calc[sqrt(144)]",
            "calc[100 * (1.05**3)]",
            "calc[sin(pi/2)]"
        ]
    
    # Safe math functions and constants
    SAFE_FUNCTIONS = {
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "asin": math.asin,
        "acos": math.acos,
        "atan": math.atan,
        "log": math.log,
        "log10": math.log10,
        "log2": math.log2,
        "exp": math.exp,
        "abs": abs,
        "round": round,
        "ceil": math.ceil,
        "floor": math.floor,
        "pow": pow,
        "min": min,
        "max": max,
    }
    
    SAFE_CONSTANTS = {
        "pi": math.pi,
        "e": math.e,
        "tau": math.tau,
    }
    
    def run(self, params: str) -> Dict[str, Any]:
        """
        Execute mathematical expression
        
        Args:
            params: Mathematical expression string
            
        Returns:
            Dict with expression and result
        """
        expression = params.strip()
        
        # Clean up expression
        expression = expression.replace("^", "**")  # Support ^ for power
        expression = expression.replace("×", "*")
        expression = expression.replace("÷", "/")
        
        # Validate expression (only allow safe characters)
        if not self._is_safe_expression(expression):
            raise ValueError(f"不安全的表達式: {expression}")
        
        # Build safe evaluation context
        safe_dict = {}
        safe_dict.update(self.SAFE_CONSTANTS)
        safe_dict.update(self.SAFE_FUNCTIONS)
        
        try:
            result = eval(expression, {"__builtins__": {}}, safe_dict)
            
            # Format result
            if isinstance(result, float):
                # Round to avoid floating point issues
                if result == int(result):
                    result = int(result)
                else:
                    result = round(result, 10)
            
            return {
                "expression": params.strip(),
                "result": result,
                "formatted": self._format_number(result)
            }
            
        except ZeroDivisionError:
            raise ValueError("除以零錯誤")
        except Exception as e:
            raise ValueError(f"計算錯誤: {str(e)}")
    
    def _is_safe_expression(self, expr: str) -> bool:
        """Check if expression is safe to evaluate"""
        # Remove allowed characters and check what's left
        allowed_pattern = r"[0-9\+\-\*\/\%\.\(\)\s\,\*\*]"
        
        # Remove numbers and operators
        remaining = re.sub(allowed_pattern, "", expr)
        
        # Check remaining are all allowed function/constant names
        words = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*", remaining)
        
        allowed_names = set(self.SAFE_FUNCTIONS.keys()) | set(self.SAFE_CONSTANTS.keys())
        
        for word in words:
            if word not in allowed_names:
                return False
        
        return True
    
    def _format_number(self, num) -> str:
        """Format number for display"""
        if isinstance(num, int):
            return f"{num:,}"
        elif isinstance(num, float):
            if num == int(num):
                return f"{int(num):,}"
            else:
                return f"{num:,.6f}".rstrip("0").rstrip(".")
        return str(num)
