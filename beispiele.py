



def addiere(a, b):
    return a + b


def begruesse(name):
    print('Hallo ' + name + '')


def pruefe(x):
    if (x < 0):
        raise Exception('Negativ nicht erlaubt')
    return x


zahl = 2
if (zahl == 1):
    print('eins')
elif (zahl == 2):
    print('zwei')
else:
    print('andere')


if (zahl > 0 and zahl < 10):
    print('klein')
if (zahl == 0 or zahl == 20):
    print('Rand')
if (not zahl == 5):
    print('nicht fuenf')


zaehler = 3
while zaehler > 0:
    print(zaehler)
    zaehler -= 1
summe = 0
summe += 5
print(summe)


print(addiere(2, 3))
begruesse('Welt')
print('Hinweis ) wichtig')
print('')
print(pruefe(5))

