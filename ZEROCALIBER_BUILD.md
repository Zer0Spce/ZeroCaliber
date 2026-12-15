# ZeroCaliber Windows x64 portable build

The Get books toolbar and its search-by-title/author actions now route exclusively to OceanofPDF in the user's external browser. Other provider choices are hidden from this interface; upstream store plugin files remain in the source tree to avoid breaking unrelated functionality. The website search uses the conventional `?s=` query parameter, which has not been verified against the live website. No automated OceanofPDF download or scraping is implemented. Users may import files they are authorized to possess using the existing Add books action.

The earlier native batch download, retry and duplicate-import changes remain in the source tree, but are not exposed by the OceanofPDF-only interface.

## Build on a prepared Linux build host

Follow [bypy/README.rst](bypy/README.rst) to prepare a Linux host, the adjacent bypy repository, Linux bootstrap dependencies and a Windows x64 QEMU VM with the dependencies listed in `bypy/windows.conf`.

```sh
./setup.py bootstrap
./setup.py build_dep windows
./setup.py win64 --dont-sign
```

The Windows packaging step retains `ZeroCaliber-portable-<version>.zip` alongside the installer in the Windows distribution directory. Extract the ZIP and start `Calibre Portable/calibre-portable.exe`.

## Acceptance checklist

- Launch from an extracted folder without installing Calibre; verify library and settings remain portable.
- Open Get books and verify it prompts for an OceanofPDF query.
- Verify search by selected title and author, cancellation, URL encoding, and the homepage shortcut.
- Verify other providers are not offered by Get books.
- Import an authorized EPUB or PDF using Add books.
- Verify conversion, device transfer and local content server functionality.

Windows runtime testing and a verified portable ZIP remain outstanding.
