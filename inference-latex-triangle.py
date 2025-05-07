import os.path
from string import Template
import argparse

parser = argparse.ArgumentParser(description='Create a triangle')
parser.add_argument('integer', metavar='n', type=int, 
                    help='an integer for the size')

def triangle(n):

    s = Template("\n $draw $color ($node) node $arg;")
    t = Template("\n $draw ($node) node[below] {$arg};")

    body = "\\begin{tikzpicture}\n"
    for i in range(n+1):
        for j in range(i+1):
            perm = set((n-i,j,i-j))
            argp = fr'{i-j},{j},{n-i}'
            if perm == {0,n}:
                col = '[purple]'
            elif 0 in perm:
                col = '[blue]'
                if len(perm) == 2:
                    col = '[green]'
            else:
                col = '[red]'
                if len(perm) == 2 and sorted([n-i,j,i-j]) == [min(perm),max(perm),max(perm)] :
                    col = '[lime]'
                if len(perm) == 1:
                    col = '[yellow]'

            body += s.substitute(draw = r'\draw', color = col, node=f'{2*j - i + 7},{2*(n-i)}', arg =r'{$\bullet$}')
            body += t.substitute(draw = r'\draw', color = col, node=f'{2*j - i + 7},{2*(n-i)}', arg=argp)
    body += "\\end{tikzpicture}\n"

    file = f"triangle{n}.tex"
    if os.path.exists(file):
        os.remove(file)
    fichier = open(file,"x")
    fichier.write(body)

    fichier.close()

if __name__ == "__main__":
    args = parser.parse_args()
    triangle(args.integer)