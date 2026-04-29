from preprocessor import preprocess
from lexer import tokenize
from parser import Parser
from code_generator import CodeGenerator


def transpile(c_code):

    # Preprocessing stage
    c_code = preprocess(c_code)

    tokens = tokenize(c_code)

    parser = Parser(tokens)
    ast = parser.parse()

    generator = CodeGenerator()
    python_code = generator.generate(ast)

    return python_code

if __name__ == "__main__":

    # Example C code
    c_code = """
    #include<stdio.h>
int main()
{
    printf("hello world");
    scanf("%d",&a);
    for(int i=0;i<10;i=i+2)
    {
        printf("HELLO");
    }

}
    """

    print("Input C Code:\n")
    print(c_code)

    python_code = transpile(c_code)

    print("\nGenerated Python Code:\n")
    print(python_code)