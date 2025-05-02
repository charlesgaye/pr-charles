import os.path
from string import Template

def rectangle(n,m,file = None, ligne = None):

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
            body += s.substitute(draw = r'\draw', color = col, node=f'{2*i},{2*j}', arg =r'{$\bullet$}')
            body += t.substitute(draw = r'\draw', color = col, node=f'{2*i},{2*j}', arg=argp)
    body += "\\end{tikzpicture}\n"

    if file == None:
        file = f"rectangle {n}x{m}.tex"
        if os.path.exists(file):
            os.remove(file)
        fichier = open(f"rectangle {n}x{m}.tex","x")
        start = "\\documentclass[12pt,a4paper,french]{article}\n\\usepackage[utf8]{inputenc}\n" + "\\usepackage{tikz}\n" + "\\begin{document}\n\\begin{align*}\n"
        end = "\\end{align*}\n\\end{document}"
        fichier.write(start + body + end)

    else :
        fichier = open(file,"r")
        lines = fichier.readlines()
        fichier.close
        if ligne == None:
            ligne = len(lines)-1
        lines.insert(ligne,body)
        fichier.writelines(lines)

    fichier.close()


rectangle(4,4)