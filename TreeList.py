"""Part A starter for the AVL tree list assignment.

Use Python 3.15.2. Complete the constructors and implement each method
marked with pass. Keep the supplied method
signatures and fields. You may add helper methods and fields.
"""

# username1 - university username of the first student
# id1       - ID number of the first student
# name1     - full name of the first student
# username2 - university username of the second student, if applicable
# id2       - ID number of the second student, if applicable
# name2     - full name of the second student, if applicable


class AVLNode:
    """A real AVL node or the shared virtual node.
     Pre:
        value is a str for a real node, or None for the shared virtual node.
    """
    def __init__(self, value: str | None):
        """Store value and initialize the node's links, height, and size."""
        self.value = value
        self.left: "AVLNode | None" = None
        self.right: "AVLNode | None" = None
        self.parent: "AVLNode | None" = None
        if value is None:
            self.height = -1
            self.size = 0
        else:
            self.height = 0
            self.size = 1
        # True iff the node is on the path from the root to the first node.
        self.on_left_spine = False


    def is_real_node(self) -> bool:
        """Return True for a real node and False for the virtual node."""
        return self.value is not None


class TreeList:
    """A zero-indexed list backed by an AVL tree.

    Eager trees maintain every subtree size. Lazy trees may leave the stored
    sizes on the left spine stale and use the finger methods for indexed
    retrieval and insertion.
    """
    
    SENTINEL = AVLNode(None)
    SENTINEL.left = SENTINEL
    SENTINEL.right = SENTINEL
    SENTINEL.parent = SENTINEL

    def __init__(self, is_lazy: bool):
        """Initialize an empty tree with one shared virtual node."""
        # is_lazy is True for a lazy tree and False for an eager (not lazy) tree.
        self.is_lazy = is_lazy
        self.root: AVLNode = TreeList.SENTINEL
        self._min_node: AVLNode = TreeList.SENTINEL
        self._max_node: AVLNode = TreeList.SENTINEL
        self._size: int = 0
        

    def length(self) -> int:
        return self._size

    def retrieve(self, i: int) -> tuple[AVLNode | None, int]:
        """Return (node, search_time), searching from the root.

        For an invalid index, return None as the node and count the path
        through the virtual gap. An empty tree has search_time 1.
        """
        if not self._size:
            return None, 1
        return self._select_from(self.root, i, 0)

    def finger_retrieve(self, i: int) -> tuple[AVLNode | None, int]:
        """Return (node, search_time) for index i, starting at the first node.

        Use the same conventions as retrieve for missing indices and empty trees.
        """
        if not self._size:
            return None, 1
        if i < 0:
            return None, 2
 
        node, steps = self._min_node, 1
        # i is relative to node: index 0 is node, 1.. are in its right subtree.
        while i > node.right.size and node.parent.is_real_node():
            i -= node.right.size + 1
            node = node.parent
            steps += 1
 
        if i == 0:
            return node, steps
        return self._select_from(node.right, i - 1, steps)

    def insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert value s at index i, starting the search at the root.

        Return (node, search_time, rotations, upwards_traversals, size_updates).
        The node in the result is the newly inserted node.
        """
        return self._insert(i, s, from_finger=False)

    def finger_insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert value s at index i, starting the search at the first node.

        Return the same five items as insert.
        """
        return self._insert(i, s, from_finger=True)

    def delete(self, x: AVLNode):
        """Delete the given node by reference."""
        # Ignore sentinel nodes or nodes already detached from the tree
        if x is None or not x.is_real_node():
            return
        if x is not self.root and not x.parent.is_real_node():
            return  # already detached
        if self._size == 1:
            if x is self.root:
                self.root = self._min_node = self._max_node = TreeList.SENTINEL
                self._size = 0
            return
 
        # Neighbours must be found before the links change.
        if x is self._min_node:
            self._min_node = self._successor(x)
        if x is self._max_node:
            self._max_node = self._predecessor(x)
 
        if not x.left.is_real_node() or not x.right.is_real_node():
            child = x.left if x.left.is_real_node() else x.right
            start = x.parent
            self._replace_child(x.parent, x, child)
            if child.is_real_node():
                child.on_left_spine = x.on_left_spine
        else:
            # Move the successor node itself (not its value) into x's place,
            # so that pointers held by the caller stay valid.
            succ = self._find_min(x.right)
            if succ.parent is x:
                start = succ
            else:
                start = succ.parent
                self._replace_child(start, succ, succ.right)
                succ.right = x.right
                succ.right.parent = succ
            succ.left = x.left
            succ.left.parent = succ
            self._replace_child(x.parent, x, succ)
            succ.height, succ.size = x.height, x.size
            succ.on_left_spine = x.on_left_spine
 
        x.left = x.right = x.parent = TreeList.SENTINEL
        self._size -= 1
        self._rebalance_upwards(start, is_insert=False)

    def list_to_array(self) -> list[str]:
        """Return values in index order."""
        result: list[str] = []
        node = self._min_node
        while node.is_real_node():
            result.append(node.value)  # type: ignore[arg-type]
            node = self._successor(node)
        return result

    def first(self) -> AVLNode | None:
        """Return the first node, or None if empty."""
        return self._min_node if self._size else None

    def last(self) -> AVLNode | None:
        """Return the last node, or None if empty."""
        return self._max_node if self._size else None

    def get_root(self) -> AVLNode | None:
        """return the root of the tree"""
        return self.root if self._size else None

    def get_height(self) -> int:
        """Return the tree height, or -1 if empty."""
        return self.root.height

    def search(self, val: str) -> int:
        """Return the first index containing val, or -1 if absent."""
        node, index = self._min_node, 0
        while node.is_real_node():
            if node.value == val:
                return index
            node, index = self._successor(node), index + 1
        return -1
    
    def _insert(self, i: int, s: str, from_finger: bool) -> tuple[AVLNode, int, int, int, int]:
        """Shared insertion logic. Assumes 0 <= i <= length()."""
        new_node = self._create_node(s)
        if not self._size:
            new_node.on_left_spine = True
            self.root = self._min_node = self._max_node = new_node
            self._size = 1
            return new_node, 1, 0, 0, 0
 
        find = self.finger_retrieve if from_finger else self.retrieve
        target, search_time = find(i)
 
        if target is None:  # append: search_time already includes the gap
            parent = self._max_node
            parent.right = new_node
            self._max_node = new_node
        elif not target.left.is_real_node():
            parent = target
            parent.left = new_node
            new_node.on_left_spine = parent.on_left_spine
            search_time += 1  # the virtual gap
            if target is self._min_node:
                self._min_node = new_node
        else:
            parent, moves = target.left, 0
            while parent.right.is_real_node():
                parent, moves = parent.right, moves + 1
            parent.right = new_node
            search_time += moves
            # A finger search reaches the predecessor of a spine node without
            # passing through it; every other path also counts target.left
            # and the virtual gap.
            if not (from_finger and target.on_left_spine):
                search_time += 2
 
        new_node.parent = parent
        self._size += 1
        counts = self._rebalance_upwards(parent, is_insert=True)
        return (new_node, search_time, *counts)
 
    def _rebalance_upwards(self, start: AVLNode,  is_insert: bool) -> tuple[int, int, int]:
        """Walk upwards from `start`, updating heights/sizes and rebalancing.
 
        Return (rotations, upwards_traversals, size_updates).
        """
        rotations = height_changes = size_updates = 0
        balancing = True
 
        while start.is_real_node():
            if balancing:
                old_height = start.height
                self._update_height(start)
                if abs(self._balance_factor(start)) == 2:
                    start, count = self._rotate(start)
                    rotations += count
                    balancing = not is_insert  # one fix completes an insertion
                else:
                    self._maintain_size(start)
                    if start.height != old_height:
                        height_changes += 1
                    else:
                        balancing = False
                        size_updates += not self._is_stale_allowed(start)
            else:
                self._maintain_size(start)
                size_updates += not self._is_stale_allowed(start)
 
            # Lazy insertion stops once balanced AND on the left spine.
            if is_insert and not balancing and self._is_stale_allowed(start):
                break
            start = start.parent
 
        return rotations, height_changes, int(size_updates)
 
    def _is_stale_allowed(self, node: AVLNode) -> bool:
        """Return True if this tree does not maintain node's size."""
        return self.is_lazy and node.on_left_spine
 
    def _maintain_size(self, node: AVLNode) -> None:
        """Recompute node's size, unless it may stay stale."""
        if not self._is_stale_allowed(node):
            self._update_size(node)
 
    def _rotate(self, node: AVLNode) -> tuple[AVLNode, int]:
        """Fix |BF| == 2. Return (new subtree root, number of rotations)."""
        if self._balance_factor(node) == 2:
            double = self._balance_factor(node.left) < 0
            if double:
                self._rotate_left(node.left)
            top = self._rotate_right(node)
        else:
            double = self._balance_factor(node.right) > 0
            if double:
                self._rotate_right(node.right)
            top = self._rotate_left(node)
        return top, 2 if double else 1
 
    def _rotate_right(self, y: AVLNode) -> AVLNode:
        """Rotate right around y and return the new subtree root."""
        x = y.left
        y.left = x.right
        if y.left.is_real_node():
            y.left.parent = y
        self._replace_child(y.parent, y, x)
        x.right = y
        y.parent = x
        y.on_left_spine = False  # x stays on the spine if y was on it
        self._update_node(y)
        self._update_node(x)
        return x
 
    def _rotate_left(self, x: AVLNode) -> AVLNode:
        """Rotate left around x and return the new subtree root."""
        y = x.right
        x.right = y.left
        if x.right.is_real_node():
            x.right.parent = x
        self._replace_child(x.parent, x, y)
        y.left = x
        x.parent = y
        y.on_left_spine = x.on_left_spine
        self._update_node(x)
        self._update_node(y)
        return y
 
    def _replace_child(self, parent: AVLNode, old: AVLNode, new: AVLNode) -> None:
        """Put new where old hangs under parent (or at the root)."""
        if not parent.is_real_node():
            self.root = new
        elif parent.left is old:
            parent.left = new
        else:
            parent.right = new
        if new.is_real_node():  # never modify the shared virtual node
            new.parent = parent
 
    def _update_node(self, node: AVLNode) -> None:
        """Recompute height and size after a rotation."""
        self._update_height(node)
        self._update_size(node)
 
    def _update_height(self, node: AVLNode) -> None:
        node.height = 1 + max(node.left.height, node.right.height)
 
    def _update_size(self, node: AVLNode) -> None:
        node.size = 1 + node.left.size + node.right.size
 
    def _balance_factor(self, node: AVLNode) -> int:
        return node.left.height - node.right.height
 
    def _select_from(self, node: AVLNode, i: int, steps: int) -> tuple[AVLNode | None, int]:
        """Find index i inside node's subtree, adding to steps."""
        while node.is_real_node():
            steps += 1
            left_size = node.left.size
            if i == left_size:
                return node, steps
            if i < left_size:
                node = node.left
            else:
                i -= left_size + 1
                node = node.right
        return None, steps + 1
 
    def _successor(self, node: AVLNode) -> AVLNode:
        """Return the next node, or the virtual node."""
        if node.right.is_real_node():
            return self._find_min(node.right)
        while node.parent.is_real_node() and node is node.parent.right:
            node = node.parent
        return node.parent
 
    def _predecessor(self, node: AVLNode) -> AVLNode:
        """Return the previous node, or the virtual node."""
        if node.left.is_real_node():
            node = node.left
            while node.right.is_real_node():
                node = node.right
            return node
        while node.parent.is_real_node() and node is node.parent.left:
            node = node.parent
        return node.parent
 
    def _find_min(self, node: AVLNode) -> AVLNode:
        """Return the leftmost node in node's subtree."""
        while node.left.is_real_node():
            node = node.left
        return node
 
    def _create_node(self, s: str) -> AVLNode:
        """Create a real node whose links point to the virtual node."""
        node = AVLNode(s)
        node.left = node.right = node.parent = TreeList.SENTINEL
        return node