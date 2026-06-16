import numpy as np

def sample_uniform_2d(n, a, b):
    """
    Generate n uniformly distributed 2D points in the square [a, b] x [a, b].

    Parameters:
        n (int): Number of points
        a (float): Lower bound
        b (float): Upper bound

    Returns:
        np.ndarray: Array of shape (n, 2) with sampled points
    """
    return np.random.uniform(a, b, size=(n, 2))

def sample_uniform_circle(n, r):
    """
    Generate n uniformly distributed 2D points inside a circle of radius r centered at (0,0).

    Parameters:
        n (int): Number of points
        r (float): Radius of the circle

    Returns:
        np.ndarray: Array of shape (n, 2)
    """
    theta = np.random.uniform(0, 2 * np.pi, n)
    radius = r * np.sqrt(np.random.uniform(0, 1, n))

    x = radius * np.cos(theta)
    y = radius * np.sin(theta)

    return np.column_stack((x, y))