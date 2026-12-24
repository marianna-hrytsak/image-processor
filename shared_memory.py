import numpy as np
from multiprocessing.shared_memory import SharedMemory


def create_shared_array(shape, dtype=np.uint8) -> tuple[SharedMemory, np.ndarray]:
    dtype = np.dtype(dtype)

    if not shape or any(dim <= 0 for dim in shape):
        raise ValueError("Shape musi zawierać dodatnie wymiary.")

    size = int(np.prod(shape)) * dtype.itemsize
    shm = SharedMemory(create=True, size=size)

    try:
        array = np.ndarray(shape, dtype=dtype, buffer=shm.buf)
    except:
        shm.close()
        shm.unlink()
        raise

    return shm, array


def attach_shared_array(name, shape, dtype=np.uint8) -> tuple[SharedMemory, np.ndarray]:
    if not shape or any(dim <= 0 for dim in shape):
            raise ValueError("Shape musi zawierać dodatnie wymiary.")
    
    shm = SharedMemory(name=name, create=False)

    try:
        array = np.ndarray(shape, dtype=np.dtype(dtype), buffer=shm.buf)
    except:
        shm.close()
        raise
    
    return shm, array


def release_shared(shm, unlink=False):
    if shm is None:
        return

    try:
        shm.close()
    finally:
        if unlink:
            try:
                shm.unlink()
            except FileExistsError:
                pass