r"""
Week 10 AI Lab - Adversarial Search: Alpha-Beta Pruning

Tree (MAX at root, depth 3, branching factor 2):

                    A (MAX)
              /                \
          B (MIN)             C (MIN)
         /      \            /      \
      D (MAX)  E (MAX)    F (MAX)  G (MAX)
      /  \     /  \       /  \     /  \
     10   9   14   18    5    4   50   3
"""

import math

# Leaf values from the problem, left to right
LEAVES = [10, 9, 14, 18, 5, 4, 50, 3]
NODE_NAMES = ["A", "B", "C", "D", "E", "F", "G"]   # internal nodes, level order

pruned = []      # branches that were cut off


def name(depth, index):
    """Name of an internal node, or the leaf value as text."""
    if depth == 3:
        return str(LEAVES[index])
    return NODE_NAMES[(2 ** depth - 1) + index]


def alpha_beta(depth, index, is_max, alpha, beta):
    # Leaf node: return its value
    if depth == 3:
        return LEAVES[index], [LEAVES[index]]

    best = -math.inf if is_max else math.inf
    best_path = []

    for child in range(2):
        child_index = index * 2 + child
        value, path = alpha_beta(depth + 1, child_index, not is_max, alpha, beta)

        if is_max:
            if value > best:
                best, best_path = value, path
            alpha = max(alpha, best)
        else:
            if value < best:
                best, best_path = value, path
            beta = min(beta, best)

        # Cut-off: remaining children cannot change the result
        if alpha >= beta:
            for rest in range(child + 1, 2):
                cut = index * 2 + rest
                pruned.append(f"{name(depth, index)} → {name(depth + 1, cut)}")
            break

    return best, [name(depth, index)] + best_path


if __name__ == "__main__":
    value, path = alpha_beta(0, 0, True, -math.inf, math.inf)

    print("Leaf values :", LEAVES)
    print("Root value  :", value)
    print("Best path   :", " → ".join(map(str, path)))
    print("Pruned      :")
    for p in pruned:
        print("   ", p)