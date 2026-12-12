import pytest
from machine68k import CPUType, Machine, Memory, MemoryError


@pytest.fixture(params=["mem", "local", "remote"])
def mem(request):
    mode = request.param
    if mode == "mem":
        yield Memory(16)
    elif mode == "local":
        m = Machine(CPUType.M68000, 16)
        yield m.mem
        m.cleanup()
    else:
        rmachine68k = pytest.importorskip("rmachine68k")
        client = request.getfixturevalue("remote_client")
        m = rmachine68k.create_machine(client, "68000", 16)
        yield m.mem


def machine68k_mem_size_test(mem):
    assert mem.get_ram_size_kib() == 16
    assert mem.get_ram_size_bytes() == 16 * 1024
    assert repr(mem) == "Memory(ram_size_kib=16)"


def machine68k_mem_rw_test(mem):
    assert mem.get_ram_size_kib() == 16

    mem.w8(0x100, 42)
    assert mem.r8(0x100) == 42

    mem.w16(0x200, 0xDEAD)
    assert mem.r16(0x200) == 0xDEAD

    mem.w32(0x300, 0xCAFEBABE)
    assert mem.r32(0x300) == 0xCAFEBABE

    mem.write(0, 0x101, 43)
    assert mem.read(0, 0x101) == 43

    mem.write(1, 0x202, 0x1234)
    assert mem.read(1, 0x202) == 0x1234

    mem.write(2, 0x304, 0x11223344)
    assert mem.read(2, 0x304) == 0x11223344

    # invalid values
    with pytest.raises(OverflowError):
        mem.w8(0x100, 0x100)
    with pytest.raises(OverflowError):
        mem.w8(0x100, -1)
    # invalid values
    with pytest.raises(OverflowError):
        mem.w16(0x100, 0x10000)
    with pytest.raises(OverflowError):
        mem.w16(0x100, -2)
    # invalid values
    with pytest.raises(OverflowError):
        mem.w32(0x100, 0x100000000)
    with pytest.raises(OverflowError):
        mem.w32(0x100, -3)
    # invalid type
    with pytest.raises(TypeError):
        mem.w8(0x100, "hello")
    # invalid type
    with pytest.raises(TypeError):
        mem.w16(0x100, "hello")
    # invalid type
    with pytest.raises(TypeError):
        mem.w32(0x100, "hello")
    # invalid width
    with pytest.raises(ValueError):
        mem.write(7, 0x202, 12)
    with pytest.raises(ValueError):
        mem.read(7, 0x202)

    # out of range
    with pytest.raises(MemoryError):
        mem.w8(0x10000, 0)
    with pytest.raises(MemoryError):
        mem.w16(0x10000, 0)
    with pytest.raises(MemoryError):
        mem.w32(0x10000, 0)
    with pytest.raises(MemoryError):
        mem.write(0, 0x10000, 0)
    with pytest.raises(MemoryError):
        mem.r8(0x10000)
    with pytest.raises(MemoryError):
        mem.r16(0x10000)
    with pytest.raises(MemoryError):
        mem.r32(0x10000)
    with pytest.raises(MemoryError):
        mem.read(0, 0x10000)


def machine68k_mem_rws_test(mem):
    mem.w8s(0x100, 42)
    assert mem.r8s(0x100) == 42
    mem.w8s(0x100, -23)
    assert mem.r8s(0x100) == -23

    mem.w16s(0x200, 0x7EAD)
    assert mem.r16s(0x200) == 0x7EAD
    mem.w16s(0x200, -0x1000)
    assert mem.r16s(0x200) == -0x1000

    mem.w32s(0x300, 0x1AFEBABE)
    assert mem.r32s(0x300) == 0x1AFEBABE
    mem.w32s(0x300, -0xAFEBABE)
    assert mem.r32s(0x300) == -0xAFEBABE

    mem.writes(0, 0x101, -43)
    assert mem.reads(0, 0x101) == -43
    mem.writes(1, 0x202, -0x1234)
    assert mem.reads(1, 0x202) == -0x1234
    mem.writes(2, 0x304, -0x11223344)
    assert mem.reads(2, 0x304) == -0x11223344

    # invalid values
    with pytest.raises(OverflowError):
        mem.w8s(0x100, 0x80)
    with pytest.raises(OverflowError):
        mem.w8s(0x100, -0x81)
    # invalid values
    with pytest.raises(OverflowError):
        mem.w16s(0x100, 0x8000)
    with pytest.raises(OverflowError):
        mem.w16s(0x100, -0x8001)
    # invalid values
    with pytest.raises(OverflowError):
        mem.w32s(0x100, 0x80000000)
    with pytest.raises(OverflowError):
        mem.w32s(0x100, -0x80000001)
    # invalid type
    with pytest.raises(TypeError):
        mem.w8s(0x100, "hello")
    # invalid type
    with pytest.raises(TypeError):
        mem.w16s(0x100, "hello")
    # invalid type
    with pytest.raises(TypeError):
        mem.w32s(0x100, "hello")
    # invalid width
    with pytest.raises(ValueError):
        mem.writes(7, 0x202, 12)
    with pytest.raises(ValueError):
        mem.reads(7, 0x202)

    # out of range
    with pytest.raises(MemoryError):
        mem.w8s(0x10000, 0)
    with pytest.raises(MemoryError):
        mem.w16s(0x10000, 0)
    with pytest.raises(MemoryError):
        mem.w32s(0x10000, 0)
    with pytest.raises(MemoryError):
        mem.writes(0, 0x10000, 0)
    with pytest.raises(MemoryError):
        mem.r8s(0x10000)
    with pytest.raises(MemoryError):
        mem.r16s(0x10000)
    with pytest.raises(MemoryError):
        mem.r32s(0x10000)
    with pytest.raises(MemoryError):
        mem.reads(0, 0x10000)


class InvalidMemAccess:
    def __init__(self, mem, mode, width, addr):
        self.mem = mem
        self.want = (mode, width, addr)

    def __enter__(self):
        self.mem.set_invalid_func(self.invalid_func)
        self.match = None
        return self

    def __exit__(self, type, value, traceback):
        self.mem.set_invalid_func(None)
        assert self.match == self.want

    def invalid_func(self, mode, width, addr):
        self.match = (mode, width, addr)


def machine68k_mem_cpu_rw_test(mem):
    assert mem.get_ram_size_kib() == 16

    mem.cpu_w8(0x100, 42)
    assert mem.cpu_r8(0x100) == 42

    mem.cpu_w16(0x200, 0xDEAD)
    assert mem.cpu_r16(0x200) == 0xDEAD

    mem.cpu_w32(0x300, 0xCAFEBABE)
    assert mem.cpu_r32(0x300) == 0xCAFEBABE

    # invalid values
    with pytest.raises(OverflowError):
        mem.cpu_w8(0x100, 0x100)
    with pytest.raises(OverflowError):
        mem.cpu_w8(0x100, -1)
    # invalid values
    with pytest.raises(OverflowError):
        mem.cpu_w16(0x100, 0x10000)
    with pytest.raises(OverflowError):
        mem.cpu_w16(0x100, -2)
    # invalid values
    with pytest.raises(OverflowError):
        mem.cpu_w32(0x100, 0x100000000)
    with pytest.raises(OverflowError):
        mem.cpu_w32(0x100, -3)
    # invalid type
    with pytest.raises(TypeError):
        mem.cpu_w8(0x100, "hello")
    # invalid type
    with pytest.raises(TypeError):
        mem.cpu_w16(0x100, "hello")
    # invalid type
    with pytest.raises(TypeError):
        mem.cpu_w32(0x100, "hello")

    # out of range
    with InvalidMemAccess(mem, "W", 0, 0x10000):
        mem.cpu_w8(0x10000, 0)
    with InvalidMemAccess(mem, "W", 1, 0x10000):
        mem.cpu_w16(0x10000, 0)
    with InvalidMemAccess(mem, "W", 2, 0x10000):
        mem.cpu_w32(0x10000, 0)
    with InvalidMemAccess(mem, "R", 0, 0x10000):
        mem.cpu_r8(0x10000)
    with InvalidMemAccess(mem, "R", 1, 0x10000):
        mem.cpu_r16(0x10000)
    with InvalidMemAccess(mem, "R", 2, 0x10000):
        mem.cpu_r32(0x10000)


def machine68k_mem_cpu_rws_test(mem):
    mem.cpu_w8s(0x100, 42)
    assert mem.cpu_r8s(0x100) == 42
    mem.cpu_w8s(0x100, -23)
    assert mem.cpu_r8s(0x100) == -23

    mem.cpu_w16s(0x200, 0x7EAD)
    assert mem.cpu_r16s(0x200) == 0x7EAD
    mem.cpu_w16s(0x200, -0x1000)
    assert mem.cpu_r16s(0x200) == -0x1000

    mem.cpu_w32s(0x300, 0x1AFEBABE)
    assert mem.cpu_r32s(0x300) == 0x1AFEBABE
    mem.cpu_w32s(0x300, -0xAFEBABE)
    assert mem.cpu_r32s(0x300) == -0xAFEBABE

    # invalid values
    with pytest.raises(OverflowError):
        mem.cpu_w8s(0x100, 0x80)
    with pytest.raises(OverflowError):
        mem.cpu_w8s(0x100, -0x81)
    # invalid values
    with pytest.raises(OverflowError):
        mem.cpu_w16s(0x100, 0x8000)
    with pytest.raises(OverflowError):
        mem.cpu_w16s(0x100, -0x8001)
    # invalid values
    with pytest.raises(OverflowError):
        mem.cpu_w32s(0x100, 0x80000000)
    with pytest.raises(OverflowError):
        mem.cpu_w32s(0x100, -0x80000001)
    # invalid type
    with pytest.raises(TypeError):
        mem.cpu_w8s(0x100, "hello")
    # invalid type
    with pytest.raises(TypeError):
        mem.cpu_w16s(0x100, "hello")
    # invalid type
    with pytest.raises(TypeError):
        mem.cpu_w32s(0x100, "hello")

    # out of range
    with InvalidMemAccess(mem, "W", 0, 0x10000):
        mem.cpu_w8s(0x10000, 0)
    with InvalidMemAccess(mem, "W", 1, 0x10000):
        mem.cpu_w16s(0x10000, 0)
    with InvalidMemAccess(mem, "W", 2, 0x10000):
        mem.cpu_w32s(0x10000, 0)
    with InvalidMemAccess(mem, "R", 0, 0x10000):
        mem.cpu_r8s(0x10000)
    with InvalidMemAccess(mem, "R", 1, 0x10000):
        mem.cpu_r16s(0x10000)
    with InvalidMemAccess(mem, "R", 2, 0x10000):
        mem.cpu_r32s(0x10000)


def machine68k_mem_block_test(mem):
    # write bytes block
    data = b"hello, world!"
    mem.w_block(0, data)
    res = mem.r_block(0, len(data))
    assert res == data
    # clear block and read back
    mem.clear_block(0x200, 100, 42)
    res = mem.r_block(0x200, 100)
    assert res == bytes([42] * 100)
    # copy block and read back
    mem.copy_block(0x200, 0x300, 20)
    res = mem.r_block(0x300, 21)
    assert res == bytes([42] * 20) + b"\0"


def machine68k_mem_cstr_test(mem):
    data = "hello, world"
    mem.w_cstr(0, data)
    assert mem.r_cstr(0) == data
    empty = ""
    mem.w_cstr(100, empty)
    assert mem.r_cstr(100) == empty


def machine68k_mem_bstr_test(mem):
    data = "hello, world"
    mem.w_bstr(0, data)
    assert mem.r_bstr(0) == data
    empty = ""
    mem.w_bstr(100, empty)
    assert mem.r_bstr(100) == empty


class TraceAssert:
    def __init__(self, mem, mode, width, addr, value):
        self.mem = mem
        self.want = (mode, width, addr, value)

    def __enter__(self):
        self.mem.set_trace_mode(True)
        self.mem.set_trace_func(self.trace_func)
        self.match = None
        return self

    def __exit__(self, type, value, traceback):
        self.mem.set_trace_mode(False)
        self.mem.set_trace_func(None)
        assert self.match == self.want

    def trace_func(self, mode, width, addr, value):
        self.match = (mode, width, addr, value)


def machine68k_mem_trace_test(mem):
    with TraceAssert(mem, "R", 0, 0x100, 0):
        mem.cpu_r8(0x100)
    with TraceAssert(mem, "R", 1, 0x100, 0):
        mem.cpu_r16(0x100)
    with TraceAssert(mem, "R", 2, 0x100, 0):
        mem.cpu_r32(0x100)
    with TraceAssert(mem, "W", 0, 0x100, 0x42):
        mem.cpu_w8(0x100, 0x42)
    with TraceAssert(mem, "W", 1, 0x100, 0xDEAD):
        mem.cpu_w16(0x100, 0xDEAD)
    with TraceAssert(mem, "W", 2, 0x100, 0xCAFEBABE):
        mem.cpu_w32(0x100, 0xCAFEBABE)


def machine68k_mem_trace_error_test(mem):
    def trace_func(mode, width, addr, value):
        raise ValueError("bonk!")

    mem.set_trace_mode(True)
    mem.set_trace_func(trace_func)
    with pytest.raises(ValueError):
        mem.cpu_r8(0x100)
    with pytest.raises(ValueError):
        mem.cpu_w8(0x100, 0)
    mem.set_trace_mode(False)
    mem.set_trace_func(None)


def machine68k_mem_invalid_access_error_test(mem):
    def invalid_func(mode, width, addr):
        raise ValueError("bonk!")

    mem.set_invalid_func(invalid_func)
    with pytest.raises(ValueError):
        mem.cpu_r8(0x100000)
    with pytest.raises(ValueError):
        mem.cpu_w8(0x100000, 0)
    mem.set_invalid_func(None)


def machine68k_mem_special_rw_error_test(mem):
    def read(addr):
        raise ValueError("blonk!")

    def write(addr, val):
        raise ValueError("blonk!")

    mem.set_special_range_read_funcs(0xBF0000, 1, read, None, None)
    mem.set_special_range_write_funcs(0xBF0000, 1, write, None, None)
    with pytest.raises(ValueError):
        mem.cpu_r8(0xBF0000)
    with pytest.raises(ValueError):
        mem.cpu_w8(0xBF0000, 42)


@pytest.mark.parametrize("address", [0x10F8000C, 0xFFFF0000])
@pytest.mark.parametrize("bits", [8, 16, 32])
def machine68k_mem_full_address_space_test(mem, address, bits):
    assert mem.get_address_bits() == 32
    value = (1 << bits) - 1
    seen = []
    width = {8: 0, 16: 1, 32: 2}[bits]
    mem.set_special_range_read_func(address & ~0xFFFF, width, lambda addr: value)
    mem.set_special_range_write_func(
        address & ~0xFFFF, width, lambda addr, data: seen.append((addr, data))
    )
    assert getattr(mem, "cpu_r%d" % bits)(address) == value
    getattr(mem, "cpu_w%d" % bits)(address, value)
    assert seen == [(address, value)]


def machine68k_mem_special_range_window_test():
    first = Memory(16)
    assert first.reserve_special_range() == 0x0FFF0000
    assert first.reserve_special_range() == 0x0FFE0000
    del first
    second = Memory(16)
    assert second.reserve_special_range() == 0x0FFF0000


# ----- himem (optional high RAM block) -----

HIMEM_BASE = 0x01000000


def machine68k_mem_himem_size_test():
    mem = Memory(16, himem_size_kib=64)
    try:
        assert mem.has_himem()
        assert mem.get_himem_size_kib() == 64
        assert mem.get_himem_size_bytes() == 64 * 1024
        assert mem.get_himem_base() == HIMEM_BASE
        assert (
            repr(mem)
            == "Memory(ram_size_kib=16, himem_size_kib=64, himem_base=0x01000000)"
        )
    finally:
        mem.cleanup()


def machine68k_mem_himem_rw_test():
    base = HIMEM_BASE
    mem = Memory(16, himem_size_kib=64)
    try:
        mem.w8(base, 42)
        assert mem.r8(base) == 42
        mem.w16(base + 2, 0xDEAD)
        assert mem.r16(base + 2) == 0xDEAD
        mem.w32(base + 4, 0xCAFEBABE)
        assert mem.r32(base + 4) == 0xCAFEBABE

        mem.write(0, base + 8, 43)
        assert mem.read(0, base + 8) == 43
        mem.write(1, base + 10, 0x1234)
        assert mem.read(1, base + 10) == 0x1234
        mem.write(2, base + 12, 0x11223344)
        assert mem.read(2, base + 12) == 0x11223344

        mem.w8s(base, -23)
        assert mem.r8s(base) == -23
        mem.w32s(base + 4, -0xAFEBABE)
        assert mem.r32s(base + 4) == -0xAFEBABE

        # out of range
        end = base + 64 * 1024
        with pytest.raises(MemoryError):
            mem.r8(end)
        with pytest.raises(MemoryError):
            mem.w16(end - 1, 0)
        with pytest.raises(MemoryError):
            mem.w32(end - 3, 0)
        # last valid 32-bit access
        mem.w32(end - 4, 0x11223344)
        assert mem.r32(end - 4) == 0x11223344
    finally:
        mem.cleanup()


def machine68k_mem_himem_cpu_rw_test():
    base = HIMEM_BASE
    mem = Memory(16, himem_size_kib=64)
    try:
        mem.cpu_w8(base, 0xAB)
        assert mem.cpu_r8(base) == 0xAB
        mem.cpu_w16(base + 2, 0xBEEF)
        assert mem.cpu_r16(base + 2) == 0xBEEF
        mem.cpu_w32(base + 4, 0x12345678)
        assert mem.cpu_r32(base + 4) == 0x12345678

        seen = []

        def invalid(mode, width, addr):
            seen.append((mode, width, addr))

        mem.set_invalid_func(invalid)
        end = base + 64 * 1024
        mem.cpu_r8(end)
        mem.cpu_w16(end, 0)
        mem.set_invalid_func(None)
        assert seen == [("R", 0, end), ("W", 1, end)]
    finally:
        mem.cleanup()


def machine68k_mem_himem_block_test():
    base = HIMEM_BASE
    mem = Memory(16, himem_size_kib=64)
    try:
        data = b"hello, world!"
        mem.w_block(base, data)
        assert mem.r_block(base, len(data)) == data
        mem.clear_block(base + 0x100, 100, 42)
        assert mem.r_block(base + 0x100, 100) == bytes([42] * 100)
        mem.copy_block(base + 0x100, base + 0x200, 20)
        assert mem.r_block(base + 0x200, 21) == bytes([42] * 20) + b"\0"

        # cross region: low -> himem and himem -> low
        mem.w_block(0x100, b"LOWDATA")
        mem.copy_block(0x100, base + 0x300, 7)
        assert mem.r_block(base + 0x300, 7) == b"LOWDATA"
        mem.copy_block(base + 0x300, 0x400, 7)
        assert mem.r_block(0x400, 7) == b"LOWDATA"

        # out of range
        with pytest.raises(MemoryError):
            mem.r_block(base + 64 * 1024 - 1, 4)
    finally:
        mem.cleanup()


def machine68k_mem_himem_cstr_test():
    base = HIMEM_BASE
    mem = Memory(16, himem_size_kib=64)
    try:
        mem.w_cstr(base, "hello, world")
        assert mem.r_cstr(base) == "hello, world"
        mem.w_cstr(base + 0x40, "")
        assert mem.r_cstr(base + 0x40) == ""
        mem.w_bstr(base + 0x100, "hello, world")
        assert mem.r_bstr(base + 0x100) == "hello, world"
        mem.w_bstr(base + 0x180, "")
        assert mem.r_bstr(base + 0x180) == ""
    finally:
        mem.cleanup()


def machine68k_mem_himem_isolation_test():
    mem = Memory(16, himem_size_kib=64)
    try:
        # low RAM out of range still raises
        with pytest.raises(MemoryError):
            mem.r8(0x10000)
        with pytest.raises(MemoryError):
            mem.w8(0x10000, 0)
        # the gap between low RAM and the himem base is invalid
        with pytest.raises(MemoryError):
            mem.r8(HIMEM_BASE - 1)
        with pytest.raises(MemoryError):
            mem.w_block(HIMEM_BASE - 1, b"x")
    finally:
        mem.cleanup()


def machine68k_mem_himem_disabled_test():
    mem = Memory(16)
    try:
        assert not mem.has_himem()
        assert mem.get_himem_base() == 0
        assert mem.get_himem_size_kib() == 0
        assert mem.get_himem_size_bytes() == 0
        assert repr(mem) == "Memory(ram_size_kib=16)"
        with pytest.raises(MemoryError):
            mem.r8(HIMEM_BASE)
    finally:
        mem.cleanup()


def machine68k_mem_himem_custom_base_test():
    base = 0x02000000
    mem = Memory(16, himem_size_kib=64, himem_base=base)
    try:
        assert mem.get_himem_base() == base
        assert (
            repr(mem)
            == "Memory(ram_size_kib=16, himem_size_kib=64, himem_base=0x02000000)"
        )
        mem.w32(base, 0x12345678)
        assert mem.r32(base) == 0x12345678
        # the default base is now invalid
        with pytest.raises(MemoryError):
            mem.r8(HIMEM_BASE)
    finally:
        mem.cleanup()


def machine68k_mem_himem_validation_test():
    # not 64 KiB aligned
    with pytest.raises(ValueError):
        Memory(16, himem_size_kib=64, himem_base=HIMEM_BASE + 1)
    # exceeds the Python cap
    with pytest.raises(ValueError):
        Memory(16, himem_size_kib=1024 * 1024 + 1)
    # overlaps low RAM (20 MiB low RAM reaches past 0x01000000)
    with pytest.raises(ValueError):
        Memory(20 * 1024, himem_size_kib=64, himem_base=HIMEM_BASE)
    # exceeds the address space (base + size crosses 4 GiB)
    with pytest.raises(ValueError):
        Memory(16, himem_size_kib=128, himem_base=0xFFFF0000)


def machine68k_mem_himem_base_warning_test():
    with pytest.warns(UserWarning):
        mem = Memory(16, himem_size_kib=64, himem_base=0x00800000)
    try:
        assert mem.get_himem_base() == 0x00800000
        mem.w8(0x00800000, 0x42)
        assert mem.r8(0x00800000) == 0x42
    finally:
        mem.cleanup()


def machine68k_mem_himem_special_range_test():
    # a himem block placed inside the default special-range window blocks it
    mem = Memory(16, himem_size_kib=64, himem_base=0x0FFF0000)
    try:
        assert mem.reserve_special_range() == 0
    finally:
        mem.cleanup()
    # a small himem block does not affect the default window
    mem2 = Memory(16, himem_size_kib=64)
    try:
        assert mem2.reserve_special_range() == 0x0FFF0000
    finally:
        mem2.cleanup()


def machine68k_machine_himem_cpu_gate_test():
    # a 24-bit CPU cannot reach a base above 0x00FFFFFF
    with pytest.raises(ValueError):
        Machine(CPUType.M68000, 16, 64)
    m = Machine(CPUType.M68020, 16, 64)
    try:
        assert m.mem.has_himem()
        assert m.mem.get_himem_base() == HIMEM_BASE
    finally:
        m.cleanup()
    # a base inside the 24-bit space works on a 68000 (with a warning)
    with pytest.warns(UserWarning):
        m2 = Machine(CPUType.M68000, 16, 64, 0x00800000)
    try:
        assert m2.mem.get_himem_base() == 0x00800000
    finally:
        m2.cleanup()
