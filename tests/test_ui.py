"""Input widgets and the main window: decimal comma, tables, stale results, drawings that cannot fail."""
import pytest

from funis.examples import EXAMPLES
from test_plane import _qt_available


@pytest.fixture(scope="module")
def app():
    if not _qt_available():
        pytest.skip("Qt cannot create an application here")
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def _type(widget, text):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    widget.lineEdit().selectAll()
    QTest.keyClicks(widget.lineEdit(), text)
    QTest.keyClick(widget.lineEdit(), Qt.Key_Return)
    return widget.value()


def test_decimal_comma_is_a_decimal_point(app):
    from funis.ui.widgets import IntSpin, Spin
    assert _type(Spin(1.0, 0.0, 100.0, 0.1, 6, "m"), "1,5") == pytest.approx(1.5)
    assert _type(Spin(1.0, 0.0, 100.0), "2.25") == pytest.approx(2.25)
    s = IntSpin(10, 1, 100000)
    _type(s, "2,5")
    assert "," not in s.lineEdit().text() and s.value() == int(s.lineEdit().text())


def test_tables_and_combo(app):
    from funis.ui.widgets import ArrayTable, Combo
    optional = ArrayTable(["s", "G"], 0)
    optional.add_row()
    optional.table.selectRow(0)
    optional.remove_rows()
    assert optional.table.rowCount() == 0
    required = ArrayTable(["x", "z"], 3)
    required.table.selectAll()
    required.remove_rows()
    assert required.table.rowCount() == 1
    required.table.item(0, 1).setText("nan")
    with pytest.raises(ValueError, match="not a number"):
        required.rows()
    assert required.rows(strict=False) == [[0.0, 0.0]]
    c = Combo([("a", "A"), ("b", "B")])
    c.set_key("b")
    c.set_key("unknown")
    assert c.key() == "a"


def test_no_stale_result_and_robust_drawings(app):
    from funis.ui.main_window import MainWindow
    w = MainWindow()
    w.load_project(EXAMPLES["Supported: Fig. 2, reaction shift on the circular path"](), run=True)
    assert w.result is not None
    w.dirty = False
    w.new_project()
    assert w.result is None and not w.results.views.drawings and w.results.tables.tabs.count() == 0
    p = EXAMPLES["Plane: catenary through a point"]()
    p.funicular.through = [12.0, 3.0]
    w.load_project(p, run=True)
    assert w.result is None and "between the supports" in w.status.text()
    for name in ("Arch: semicircular arch under a horizontal action", "Arch: pointed arch under a horizontal action"):
        p = EXAMPLES[name]()
        p.arch.lam = 100.0
        w.load_project(p, run=True)
        assert w.result is not None and "solved" in w.status.text(), w.status.text()
    w.deleteLater()  # not close(): closing stores the window geometry in the user's settings
