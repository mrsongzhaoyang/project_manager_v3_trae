def human_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f'{num_bytes} B'
    if num_bytes < 1024**2:
        return f'{num_bytes / 1024:.1f} KB'
    return f'{num_bytes / (1024 ** 2):.1f} MB'
