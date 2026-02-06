import os.path
from string import Template
import argparse

parser = argparse.ArgumentParser(description='Create a triangle')
parser.add_argument('height', metavar='n', type=int, 
                    help='an integer for the height')
parser.add_argument('width', metavar='m', type=int, 
                    help='an integer for the width')

def rectangle(n,m):

    s = Template("\n $draw $color ($node) node $arg;")
    t = Template("\n $draw ($node) node[below] {$arg};")

    body = "\\begin{tikzpicture}\n"
    for j in range(m):
        for i in range(n):
            if (i,j) in [(0,0),(0,m-1),(n-1,0),(n-1,m-1)]:
                col = '[purple]'
                argp = r'$\pi$ \(<\)1,2\(>\)'
            elif i == 0 or  i ==n-1:
                col = '[blue]'
                argp = fr'$\pi$ 0,{j} \(<\)2\(>\)'
            elif j == 0 or j == m-1:
                col = '[blue]'
                argp = fr'$\pi$ {i},0 \(<\)2\(>\)'
            else:
                col = '[red]'
                argp = fr'$\pi$ {i},{j} \(<\)1\(>\)'
            argp = fr'{i},{j}'    
            body += s.substitute(draw = r'\draw', color = col, node=f'{2*i},{2*j}', arg =r'{$\bullet$}')
            body += t.substitute(draw = r'\draw', color = col, node=f'{2*i},{2*j}', arg=argp)
    body += "\\end{tikzpicture}\n"

    file = f"rectangle{n}x{m}.tex"
    if os.path.exists(file):
        os.remove(file)
    fichier = open(file,"x")
    fichier.write(body)

    fichier.close()


if __name__ == "__main__":
    args = parser.parse_args()
    rectangle(args.height,args.width)
