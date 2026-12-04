'''
Polya and Burnside stuff
'''

#         0 1 2      6 3 0
#         3 4 5  ->  7 4 1
#         6 7 8      8 5 2
#         perm = [2, 5, 8, 1, 4, 7, 0, 3, 6]


#=========BURNSIDE===== viskarik btw
def cycles(perm: list[int]) -> list[list[int]]:
    '''
    Decomposes a permutation into disjoint cycles

    :param perm: list[int], A permutation, perm[i] is where cell i goes

    :return: list[list[int]], A list of cycles, every cell appears in exactly one cycle.
    Fixed cells are cycles of length 1.

    Example: rotation 90 on 3x3 -> [[0, 2, 8, 6], [1, 5, 7, 3], [4]]
    '''
    out = []
    visited = set()
    for i,_ in enumerate(perm):
        if i in visited:
            continue
        cycle = []
        j=i
        while j not in visited:
            cycle.append(j)
            visited.add(j)
            j=perm[j]
        out.append(cycle)
    return out


def cycle_lengths(perm: list[int]) -> list[int]:
    '''
    Returns lengths of all disjoint cycles of a permutation

    :param perm: list[int], A permutation, perm[i] is where cell i goes

    :return: list[int], Lengths of the cycles, their sum equals len(perm)

    Example: rotation 90 on 3x3 -> [4, 4, 1]
    '''
    return [len(lst) for lst in cycles(perm)]


def group_cycle_lengths(group: list[list[int]]) -> list[list[int]]:
    '''
    Finds cycle lengths for every permutation of the group

    :param group: list[list[int]], A list of permutations

    :return: list[list[int]], Cycle lengths for each permutation, in the same order as group

    Example: identity on 3x3 -> [1, 1, 1, 1, 1, 1, 1, 1, 1]
    '''
    return [cycle_lengths(lst) for lst in group]


def burnside(group: list[list[int]], colors: int = 3) -> int:
    '''
    Counts non-equivalent fillings of the board using Burnside's lemma

    Number of orbits = (1 / |G|) * sum over g of colors ** (number of cycles of g)

    :param group: list[list[int]], A list of permutations (the symmetry group)
    :param colors: int, Number of possible cell states, by default 3 (x, 0, empty)

    :return: int, Number of fillings that are different up to symmetry

    Example: default 3x3 board, 8 symmetries -> 2862
    '''
    #.  1                  |cycle len g|
    #.  -   *   sum(colors^             )
    #. |G|
    #colors = 3 (X O EMPT)

    return sum((colors**len(cycle_lengths(g)) for g in group))//len(group)


#=========POLYA======= poya p o u pp p p
def cycle_index(group: list[list[int]]) -> dict[tuple[int, ...], int]:
    '''
    Builds the cycle index of the group

    Groups permutations by their cycle type (sorted cycle lengths)
    and counts how many permutations have each type.

    :param group: list[list[int]], A list of permutations

    :return: dict[tuple[int, ...], int], Key is a sorted tuple of cycle lengths,
    value is how many permutations of the group have this cycle type

    Example: for 3x3 rotations 90 and 270 both give (1, 4, 4) -> {(1, 4, 4): 2, ...}
    '''
    out = {}
    for perm in group_cycle_lengths(group):
        perm = tuple(sorted(perm))
        out[perm] = out.get(perm,0)+1
    return out

def count_fixed(lengths, a, b):
    '''
    your mom
    '''
    if a < 0 or b < 0:
        return 0
    if not lengths:
        return 1 if a == 0 and b == 0 else 0
    first, rest = lengths[0], lengths[1:]
    return (count_fixed(rest, a - first, b)
        + count_fixed(rest, a, b - first)
        + count_fixed(rest, a, b))


def polya(group: list[list[int]], a: int, b: int) -> int:
    '''
    Counts non-equivalent boards with exactly a crosses and b noughts using Polya's theorem

    In the cycle index every cycle of length i is replaced with (x^i + y^i + 1),
    the answer is the coefficient of x^a * y^b divided by |G|.

    :param group: list[list[int]], A list of permutations (the symmetry group)
    :param a: int, Number of crosses
    :param b: int, Number of noughts

    :return: int, Number of boards with a crosses and b noughts, different up to symmetry,
    0 if a + b is greater than number of cells

    Example: 3x3, a=1, b=0 -> 3 (corner, edge, center)
    '''
    if a+b>len(group[0]):
        return 0

    data = cycle_index(group)
    out = 0
    for k,v in data.items():
        out+=count_fixed(k,a,b)*v
    return out//len(group)


def polya_legal_sum(group: list[list[int]]) -> int:
    '''
    Counts all non-equivalent boards with legal numbers of crosses (a) and noughts (b),
    where X moves first: a == b or a == b + 1, and a + b <= total cells.

    :param group: list[list[int]], A list of permutations (the symmetry group)

    :return: int, A number of legal sums by polya
    '''
    n_cells = len(group[0])
    total = 0

    for b in range(n_cells // 2 + 1):
        total += polya(group, b, b)
        if 2 * b + 1 <= n_cells:
            total += polya(group, b + 1, b)

    return total


#she test zrobyty i vso
