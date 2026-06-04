# glyphs = ['L', 'S']
# # rules = lambda g: 'LS' if g == 'L' else 'L' if g == 'S' else ''

# def rules(g: str, l):
#     if not any((isinstance(l, c) for c in (list,str))):
#         raise ValueError
#     s = ''
#     if g in l:
#         for v in l[l.index(g):]:
#             s += v
#     return s


# def quasiperiodic_chain(iterations, glyphs, rules):
#     if iterations != 0:
#         new_glyphs = rules(glyphs, glyphs)
#         return quasiperiodic_chain(iterations-1, new_glyphs, rules(new_glyphs, glyphs))

# print([rules(f'{v}', ['L','S']) for v in ['L', 'S', 'Q']])

# print([quasiperiodic_chain(v, 'LS', rules) for v in range(1,5)])

# Define substitution rules as a dictionary
# rules_dict = {
#     'L': 'LMS',
#     'M': 'MS',
#     'S': 'L',
# }

rules_dict = {
    'L': 'LS',
    'S': 'L',
}

# Generalized rules function that uses a dictionary for flexible substitution
def rules(g: str, rules_dict: dict) -> str:
    return rules_dict.get(g, '')  # Return an empty string if `g` has no rule

# Quasiperiodic chain function with generalized rules
def quasiperiodic_chain(iterations: int, start: str, rules_dict: dict) -> str:
    if iterations == 0:
        return start
    else:
        # Apply the substitution rule from the dictionary to each character
        expanded = ''.join(rules(g, rules_dict) for g in start)
        # Recursively build the sequence
        return quasiperiodic_chain(iterations - 1, expanded, rules_dict)

# Test the generalized function with different iterations
# for i in range(1, 10):
#     print(f"Iteration {i}: {quasiperiodic_chain(i, 'L', rules_dict)}")

if __name__ == '__main__':
    import sys
    print(quasiperiodic_chain(int(sys.argv[1]), 'L', {'L': 'LS', 'S': 'L'}))