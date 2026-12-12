# Change Log

## [0.5.3][9] (2026-12-12)

* memory: added an optional high RAM block ("himem") above the 24-bit address
  space with a configurable, 64 KiB-aligned base (default `0x01000000`)
* new `Memory(..., himem_size_kib=, himem_base=)` and
  `Machine(..., himem_size_kb=, himem_base=)` arguments; a base above
  `0x00FFFFFF` requires a 32-bit addressing CPU
* added `HIMEM_DEFAULT_BASE`/`HIMEM_MAX_KIB` module constants and
  `has_himem()`/`get_himem_base()`/`get_himem_size_kib()`/`get_himem_size_bytes()`
  accessors
* block and string helpers now work across low RAM and himem
* tests: himem sizes, r/w, block/string, isolation, custom base, validation,
  warnings, special-range overlap, CPU gate, and CPU execution from himem

## [0.5.2][8] (2026-11-19)

* memory: dispatch callbacks across the full 32-bit address space and expose `get_address_bits()` (#17)
* added GitHub action for releases
* fixed local version for TestPyPI uploads and published main builds to TestPyPI
* contributors: Stefan Reinauer (#17)

## [0.5.1][7] (2026-11-09)

* automated release build and publication of tested wheels for CPython 3.11-3.15 across supported platforms (#16)
* contributors: Stefan Reinauer (#16)

## [0.5.0][6] (2026-11-03)

* added support for Python 3.14 and 3.15
* fixed MC68881 extended arithmetic for exponent-zero values (#10)
* fixed Windows opcode table over-read and JMP/CAS opcode collision (#12, #13)
* fixed Windows build tool executable path (#11)
* updated build-system requirements for current package metadata (#14)
* renamed the GitHub Actions test workflow (#15)
* contributors: Thomas Dye (#11, #12, #13) and Stefan Reinauer (#14, #15)

## [0.4.1][5] (2025-12-21)

* fix for Python 3.12 and rpyc
* added support for Python 3.13

## [0.4.0][4] (2025-12-20)

* rewrote machine's execute
* rewrote and simplified traps
* more tests
* add support for rmachine68k
* added greenlet support
* added benchmarks
* applied mushashi time slice fix (#107)
* removed Python 3.7 and added 3.12

## [0.3.0][3] (2024-08-25)

* fixed build with newer setuptools

## [0.2.0][2] (2024-02-18)

* Updated musashi code base to 2158f7081001f89145283d291ee501321e8dc26d
  from (2024-02-08)

## [0.1.0][1] (2023-12-31)

* First public release
* Moved machine implementation from `amitools`


[1]: https://github.com/cnvogelg/machine68k/tree/v0.1.0
[2]: https://github.com/cnvogelg/machine68k/tree/v0.2.0
[3]: https://github.com/cnvogelg/machine68k/tree/v0.3.0
[4]: https://github.com/cnvogelg/machine68k/tree/v0.4.0
[5]: https://github.com/cnvogelg/machine68k/tree/v0.4.1
[6]: https://github.com/cnvogelg/machine68k/tree/v0.5.0
[7]: https://github.com/cnvogelg/machine68k/tree/v0.5.1
[8]: https://github.com/cnvogelg/machine68k/tree/v0.5.2
[9]: https://github.com/cnvogelg/machine68k/tree/v0.5.3
