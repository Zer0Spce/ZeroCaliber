# License: GPLv3 Copyright: 2011, John Schember <john@nachtimwald.com>

from functools import partial

from calibre.gui2 import error_dialog
from calibre.gui2.actions import InterfaceAction
from calibre.utils.localization import _


class StoreAction(InterfaceAction):
    name = 'Store'
    action_spec = (
        _('Get books'),
        'store.png',
        _('Search OceanofPDF'),
        _('G'),
    )
    action_add_menu = True
    action_menu_clone_qaction = _('Search for e-books')

    def genesis(self) -> None:
        self.qaction.triggered.connect(self.do_search)
        self.store_menu = self.qaction.menu()
        assert self.store_menu is not None
        cm = partial(self.create_menu_action, self.store_menu)
        for x, t in [('author', _('this author')), ('title', _('this title')), ('book', _('this book'))]:
            func = getattr(self, 'search_{}'.format('author_title' if x == 'book' else x))
            ac = cm(x, _('Search for %s') % t, triggered=func)
            setattr(self, 'action_search_by_' + x, ac)
        self.store_menu.addSeparator()
        cm('ebook download manager', _('E-book Download Manager'), triggered=self.download_manager)
        cm('oceanofpdf website', _('Open OceanofPDF website'), triggered=self.open_oceanofpdf)

    def open_oceanofpdf(self) -> None:
        from calibre.gui2 import open_url

        open_url('https://oceanofpdf.com/')

    def download_manager(self) -> None:
        from urllib.parse import unquote, urlsplit

        from qt.core import QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QCheckBox
        from calibre.utils.filenames import ascii_filename

        dialog = QDialog(self.gui)
        dialog.setWindowTitle(_('E-book Download Manager'))
        layout = QVBoxLayout(dialog)
        form = QFormLayout()
        layout.addLayout(form)
        search = QLineEdit(dialog)
        search.setPlaceholderText(_('Title, author or ISBN'))
        form.addRow(_('OceanofPDF search:'), search)
        search_button = QPushButton(_('Search website'), dialog)
        layout.addWidget(search_button)
        search_button.clicked.connect(lambda: self.search(search.text()))
        search.returnPressed.connect(lambda: self.search(search.text()))

        hint = QLabel(_('For books you are authorized to obtain, paste an HTTPS link directly to an EPUB or PDF file. Website pages are not direct file links.'), dialog)
        hint.setWordWrap(True)
        layout.addWidget(hint)
        link = QLineEdit(dialog)
        link.setPlaceholderText('https://...')
        form2 = QFormLayout()
        form2.addRow(_('Authorized file URL:'), link)
        layout.addLayout(form2)
        rights = QCheckBox(_('I have permission to download this book, or it is in the public domain.'), dialog)
        layout.addWidget(rights)
        download = QPushButton(_('Download and import into library'), dialog)
        download.setEnabled(False)
        rights.toggled.connect(download.setEnabled)
        layout.addWidget(download)

        def enqueue() -> None:
            try:
                url = link.text().strip()
                parts = urlsplit(url)
                name = unquote(parts.path.rsplit('/', 1)[-1])
                if parts.scheme.lower() != 'https' or not parts.hostname or parts.username or parts.password:
                    raise ValueError(_('Enter a valid HTTPS file URL.'))
                ext = name.rsplit('.', 1)[-1].lower()
                if ext not in ('epub', 'pdf'):
                    raise ValueError(_('The URL must point to an EPUB or PDF file.'))
                if not rights.isChecked():
                    return
                filename = ascii_filename(name.rsplit('.', 1)[0][:60]) + '.' + ext
                self.gui.download_ebook(url, filename=filename, retry_count=2, skip_duplicates=True)
                link.clear()
                rights.setChecked(False)
            except ValueError as err:
                error_dialog(dialog, _('Invalid download link'), str(err), show=True)

        download.clicked.connect(enqueue)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=dialog)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.resize(540, 260)
        dialog.exec()

    def load_menu(self) -> None:
        # ZeroCaliber exposes only the configured website in Get books.
        pass

    def do_search(self) -> None:
        self.search()

    def search(self, query: str | dict[str, str] = '') -> None:
        from urllib.parse import urlencode

        from qt.core import QInputDialog
        from calibre.gui2 import open_url

        if isinstance(query, dict):
            query = ' '.join(query.get(key, '') for key in ('title', 'author'))
        query = query.strip()
        if not query:
            query, accepted = QInputDialog.getText(self.gui, _('OceanofPDF'), _('Search by title, author or ISBN:'))
            if not accepted:
                return
        query = query.strip()
        url = 'https://oceanofpdf.com/'
        if query:
            url += '?' + urlencode({'s': query})
        open_url(url)

    def _get_selected_row(self) -> int | None:
        view = self.gui.current_view()
        assert view is not None
        rows = view.selectionModel().selectedRows()
        if not rows or len(rows) == 0:
            return None
        return rows[0].row()

    def _get_author(self, row: int) -> str:
        authors = []

        if self.gui.current_view() is self.gui.library_view:
            a = self.gui.library_view.model().authors(row)
            assert a is not None
            authors = a.split(',')
        else:
            view = self.gui.current_view()
            assert view is not None
            mi = view.model().get_book_display_info(row)
            authors = mi.authors

        corrected_authors = []
        for x in authors:
            a = x.split('|')
            a.reverse()
            a = ' '.join(a)
            corrected_authors.append(a)

        return ' & '.join(corrected_authors).strip()

    def search_author(self) -> None:
        row = self._get_selected_row()
        if row is None:
            error_dialog(self.gui, _('Cannot search'), _('No book selected'), show=True)
            return
        self.search({'author': self._get_author(row)})

    def _get_title(self, row: int) -> str:
        title = ''
        if self.gui.current_view() is self.gui.library_view:
            title = self.gui.library_view.model().title(row)
        else:
            view = self.gui.current_view()
            assert view is not None
            mi = view.model().get_book_display_info(row)
            title = mi.title

        return title.strip()

    def search_title(self) -> None:
        row = self._get_selected_row()
        if row is None:
            error_dialog(self.gui, _('Cannot search'), _('No book selected'), show=True)
            return
        self.search({'title': self._get_title(row)})

    def search_author_title(self) -> None:
        row = self._get_selected_row()
        if row is None:
            error_dialog(self.gui, _('Cannot search'), _('No book selected'), show=True)
            return
        self.search({'author': self._get_author(row), 'title': self._get_title(row)})

