# ZeroCaliber Windows x64 portable build

This branch extends the native Get books interface with a download manager menu, batch selection, format preferences, retries and duplicate-safe import. Existing Calibre conversion, store configuration, Jobs, device transfer and content server functionality is retained. No OceanofPDF provider is included.

## Build on a prepared Linux build host

Follow [bypy/README.rst](bypy/README.rst) to prepare a Linux host, the adjacent bypy repository, Linux bootstrap dependencies and a Windows x64 QEMU VM with the dependencies listed in `bypy/windows.conf`.

From the ZeroCaliber checkout:

```sh
./setup.py bootstrap
./setup.py build_dep windows
./setup.py win64 --dont-sign
```

The Windows packaging step retains `ZeroCaliber-portable-<version>.zip` alongside the installer in the Windows distribution directory. This is an unsigned development build. Extract the ZIP and start `Calibre Portable/calibre-portable.exe`. Do not distribute an archive as verified until the following checks have passed on a clean Windows x64 machine.

## Acceptance checklist

- Launch from an extracted folder without installing Calibre; verify library and settings remain portable.
- Open Get books > E-book Download Manager; search an authorized source.
- Select multiple results and exercise EPUB-only, PDF-only, and preferred-format selections.
- Check Jobs for queued downloads; confirm successful files import with embedded metadata.
- Repeat a download with Skip duplicates enabled and confirm no second library entry is created.
- Simulate a transient network failure and check the retry log; confirm permanent errors are surfaced.
- Exercise existing conversion, device transfer and local content server functions.
- Verify no regression in ordinary Get books search and single-book downloads.

A full Windows runtime build has not yet been performed on this branch.
