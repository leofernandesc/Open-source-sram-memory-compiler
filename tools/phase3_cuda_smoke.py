#!/usr/bin/env python3
"""Verify WSL CUDA device access with an actual FP64 kernel, without a toolkit."""
import ctypes as ct
import json
import time

PTX = b"""
.version 7.0
.target sm_80
.address_size 64
.visible .entry add_fp64(
    .param .u64 a, .param .u64 b, .param .u64 out, .param .u32 n
) {
    .reg .pred %p;
    .reg .b32 %r<7>;
    .reg .b64 %rd<8>;
    .reg .f64 %f<3>;
    ld.param.u64 %rd0, [a];
    ld.param.u64 %rd1, [b];
    ld.param.u64 %rd2, [out];
    ld.param.u32 %r0, [n];
    mov.u32 %r1, %ctaid.x;
    mov.u32 %r2, %ntid.x;
    mov.u32 %r3, %tid.x;
    mad.lo.u32 %r4, %r1, %r2, %r3;
    setp.ge.u32 %p, %r4, %r0;
    @%p bra DONE;
    mul.wide.u32 %rd3, %r4, 8;
    add.u64 %rd4, %rd0, %rd3;
    add.u64 %rd5, %rd1, %rd3;
    add.u64 %rd6, %rd2, %rd3;
    ld.global.f64 %f0, [%rd4];
    ld.global.f64 %f1, [%rd5];
    add.rn.f64 %f2, %f0, %f1;
    st.global.f64 [%rd6], %f2;
DONE:
    ret;
}
"""


def main():
    cuda = ct.CDLL("libcuda.so.1")

    def call(name, *args):
        code = getattr(cuda, name)(*args)
        if code:
            error = ct.c_char_p()
            cuda.cuGetErrorName(code, ct.byref(error))
            raise RuntimeError(f"{name}: {code} {error.value}")

    call("cuInit", 0)
    version, count, device = ct.c_int(), ct.c_int(), ct.c_int()
    call("cuDriverGetVersion", ct.byref(version))
    call("cuDeviceGetCount", ct.byref(count))
    if count.value != 1:
        raise RuntimeError(f"Expected one GPU, found {count.value}")
    call("cuDeviceGet", ct.byref(device), 0)
    name = ct.create_string_buffer(256)
    call("cuDeviceGetName", name, len(name), device)
    major, minor = ct.c_int(), ct.c_int()
    call("cuDeviceGetAttribute", ct.byref(major), 75, device)
    call("cuDeviceGetAttribute", ct.byref(minor), 76, device)
    context, module, kernel = ct.c_void_p(), ct.c_void_p(), ct.c_void_p()
    call("cuCtxCreate_v2", ct.byref(context), 0, device)
    pointers = []
    try:
        free, total = ct.c_size_t(), ct.c_size_t()
        call("cuMemGetInfo_v2", ct.byref(free), ct.byref(total))
        n = 65536
        data_type = ct.c_double * n
        a = data_type(*(i * .25 for i in range(n)))
        b = data_type(*(i * -.125 + 3 for i in range(n)))
        out = data_type()
        size = ct.c_size_t(ct.sizeof(a))
        for _ in range(3):
            pointer = ct.c_uint64()
            call("cuMemAlloc_v2", ct.byref(pointer), size)
            pointers.append(pointer)
        for pointer, host in zip(pointers, (a, b)):
            call("cuMemcpyHtoD_v2", pointer, ct.cast(host, ct.c_void_p), size)
        call("cuModuleLoadData", ct.byref(module), ct.c_char_p(PTX))
        call("cuModuleGetFunction", ct.byref(kernel), module, b"add_fp64")
        count_arg = ct.c_uint32(n)
        params = (ct.c_void_p * 4)(
            *(ct.cast(ct.byref(p), ct.c_void_p) for p in pointers),
            ct.cast(ct.byref(count_arg), ct.c_void_p),
        )
        start = time.perf_counter()
        call("cuLaunchKernel", kernel, (n + 255) // 256, 1, 1,
             256, 1, 1, 0, ct.c_void_p(), params, ct.c_void_p())
        call("cuCtxSynchronize")
        elapsed = time.perf_counter() - start
        call("cuMemcpyDtoH_v2", ct.cast(out, ct.c_void_p), pointers[2], size)
        error = max(abs(out[i] - (a[i] + b[i])) for i in range(n))
        if error != 0:
            raise RuntimeError(f"FP64 mismatch: {error}")
        print(json.dumps({
            "status": "PASS_CUDA_SMOKE", "gpu": name.value.decode(),
            "driver_api": version.value, "compute_capability": f"{major.value}.{minor.value}",
            "free_vram_bytes": free.value, "total_vram_bytes": total.value,
            "elements": n, "max_abs_error": error, "kernel_sync_seconds": elapsed,
            "qualification": "DIAGNOSTIC_ONLY", "signoff_achieved": False,
        }, indent=2))
    finally:
        for pointer in pointers:
            call("cuMemFree_v2", pointer)
        if module.value:
            call("cuModuleUnload", module)
        call("cuCtxDestroy_v2", context)


if __name__ == "__main__":
    main()
