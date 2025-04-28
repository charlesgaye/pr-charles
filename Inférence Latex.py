
from string import Template

def rectangle(n,m):
    s = Template("\n $draw $color ($node) node $arg;")
    t = Template("\n $draw ($node) node[below] {$arg};")
    fichier = open(f"rectangle {n}x{m}.txt","x")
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
            fichier.write(s.substitute(draw = r'\draw', color = col, node=f'{2*i},{2*j}', arg =r'{$\bullet$}'))
            fichier.write(t.substitute(draw = r'\draw', color = col, node=f'{2*i},{2*j}', arg=argp))
    fichier.close()

rectangle(4,4)