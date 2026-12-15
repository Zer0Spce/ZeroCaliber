# ZeroCaliber Windows x64 portable build

The Get books toolbar and its search-by-title/author actions now route exclusively to OceanofPDF in the user's external browser. Other provider choices are hidden from this interface; upstream store plugin files remain in the source tree to avoid breaking unrelated functionality. The website search uses the `?s=` query parameter confirmed in a saved homepage HTML file; live result and detail pages have not been verified. No automatic OceanofPDF search-result extraction or site-specific download scraping is implemented. The E-book Download Manager accepts an authorized direct HTTPS EPUB/PDF URL and queues it for download, retry and duplicate-safe import. Users may also import local files using Add books.

The native batch download search UI remains in the source tree but is not exposed by the OceanofPDF-only interface. Direct URL downloads use the existing Jobs queue and opt into retries and duplicate handling.

## Windows CI package

The ZeroCaliber Windows Portable workflow packages a checksum-verified upstream runtime with the modified Python modules as a source overlay. Start `ZeroCaliber.cmd` in the extracted portable folder; the ordinary upstream launcher does not activate the overlay. The workflow must pass its runtime import smoke test before uploading the ZIP.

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
