"""Check shape, dtype and coordinates for asymmetric multidimensional reference data."""
from pathlib import Path
import sys

import h5py
import netCDF4
import numpy as np
import rdata
from scipy import io

shapes = {"gain":(2,3), "power":(3,2,4), "sweep":(2,1,5), "cube":(2,3,1,4)}


def expected(shape):
    # Different weights per axis expose permutations and accidental flattening.
    axes = np.indices(shape, dtype=np.float64)
    return sum(axes[d] * (10 ** d) for d in range(len(shape))) - 3.25


def generate(root):
    root.mkdir(exist_ok=False)
    values = {name:expected(shape) for name,shape in shapes.items()}
    io.savemat(root/"signals.mat", values, format="5", do_compression=False)
    with h5py.File(root/"signals.h5", "w", libver="earliest") as file:
        for name, array in values.items():
            file.create_dataset(name, data=array, dtype="<f8")
    with io.netcdf_file(str(root/"signals.nc"), mode="w", version=1) as file:
        for name, array in values.items():
            dims = tuple(f"{name}_{i}" for i in range(array.ndim))
            for axis,size in zip(dims,array.shape,strict=True):
                file.createDimension(axis,size)
            file.createVariable(name,"d",dims)[:] = array
    rdata.write_rds(root/"signals.rds", values, compression="gzip",format_version=3)


def check(name, arrays):
    if set(arrays) != set(shapes):
        raise ValueError(f"{name} variable names differ")
    for key, shape in shapes.items():
        data = np.asarray(arrays[key])
        if data.dtype.kind!="f" or data.dtype.itemsize!=8 or data.shape!=shape:
            raise ValueError(f"{name}/{key} expected {shape} binary64, got {data.shape} {data.dtype}")
        np.testing.assert_array_equal(data,expected(shape),err_msg=f"{name}/{key}")
    print("PASS",name,"4 arrays, 64 exact coordinates")


def reverse_netcdf(root):
    path=root/"independent.nc"
    with netCDF4.Dataset(path,"w",format="NETCDF3_64BIT_OFFSET") as file:
        for key,shape in shapes.items():
            names=tuple(f"{key}_{i}" for i in range(len(shape)))
            for name, size in zip(names,shape,strict=True):
                file.createDimension(name,size)
            file.createVariable(key,"f8",names)[:] = expected(shape)
    with io.netcdf_file(str(path),mode="r",mmap=False) as file:
        check("NetCDF 64-bit offset",{k:v[:].copy() for k,v in file.variables.items()})


def negative():
    for failure in ("transpose","squeeze","reorder","single","missing"):
        values={k:expected(s) for k,s in shapes.items()}
        if failure=="transpose":
            values["power"]=values["power"].T
        elif failure=="squeeze":
            values["sweep"]=values["sweep"].squeeze()
        elif failure=="reorder":
            values["gain"]=values["gain"][:,::-1]
        elif failure=="single":
            values["cube"]=values["cube"].astype("f4")
        else:
            del values["gain"]
        try:
            check(failure,values)
        except (ValueError,AssertionError):
            continue
        raise ValueError(f"missed {failure}")
    print("PASS reversed axes, lost singleton, reordered samples, precision loss and missing array rejected")


def verify(root):
    def mat(path):
        return {k:v for k,v in io.loadmat(path).items() if not k.startswith("__")}
    check("MAT",mat(root/"signals.mat"))
    with h5py.File(root/"signals.h5") as file:
        check("HDF5",{key:ds[:] for key,ds in file.items()})
    with netCDF4.Dataset(root/"signals.nc","r") as file:
        check("NetCDF",{key:ds[:] for key,ds in file.variables.items()})
    check("RDS",rdata.read_rds(root/"signals.rds"))


if __name__=="__main__":
    path=Path(sys.argv[2])
    if sys.argv[1]=="generate":
        generate(path)
    elif sys.argv[1]=="check":
        verify(path)
    elif sys.argv[1]=="reverse":
        check("Octave MAT",{k:v for k,v in io.loadmat(path/"octave.mat").items() if not k.startswith("__")})
        with h5py.File(path/"octave.h5") as h:
            check("Octave HDF5",{key:h[key]["value"][:].T for key in h})
        reverse_netcdf(path)
        negative()
        check("R XDR v2",rdata.read_rda(path/"base.RData"))
        check("R XDR v3",rdata.read_rds(path/"base.rds"))
    else:
        raise SystemExit("Use generate, check or reverse followed by a directory.")
