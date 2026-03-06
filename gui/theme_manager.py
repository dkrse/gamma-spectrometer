"""
Theme manager (light/dark mode) for the application.
"""

class ThemeManager:
    """Application theme manager."""

    @staticmethod
    def get_light_stylesheet():
        """Returns the light mode stylesheet."""
        return """
        /* Light Mode - default Qt style */
        QMainWindow, QDialog, QWidget {
            background-color: #f5f5f5;
            color: #212121;
        }

        QMenuBar {
            background-color: #ffffff;
            color: #212121;
        }

        QMenuBar::item:selected {
            background-color: #e0e0e0;
        }

        QMenu {
            background-color: #ffffff;
            color: #212121;
            border: 1px solid #bdbdbd;
        }

        QMenu::item:selected {
            background-color: #2196F3;
            color: white;
        }

        QPushButton {
            background-color: #ffffff;
            color: #212121;
            border: 1px solid #bdbdbd;
            border-radius: 3px;
            padding: 5px 15px;
        }

        QPushButton:hover {
            background-color: #e3f2fd;
            border-color: #2196F3;
        }

        QPushButton:pressed {
            background-color: #bbdefb;
        }

        QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
            background-color: #ffffff;
            color: #212121;
            border: 1px solid #bdbdbd;
            border-radius: 3px;
            padding: 3px;
        }

        QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
            border-color: #2196F3;
        }

        QGroupBox {
            border: 1px solid #bdbdbd;
            border-radius: 5px;
            margin-top: 10px;
            font-weight: bold;
        }

        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 0 5px;
            background-color: #f5f5f5;
        }

        QTableWidget {
            background-color: #ffffff;
            alternate-background-color: #f5f5f5;
            gridline-color: #e0e0e0;
        }

        QHeaderView::section {
            background-color: #e0e0e0;
            color: #212121;
            padding: 5px;
            border: none;
            font-weight: bold;
        }

        QStatusBar {
            background-color: #ffffff;
            color: #212121;
        }

        QTabWidget::pane {
            border: 1px solid #bdbdbd;
            background-color: #ffffff;
        }

        QTabBar::tab {
            background-color: #e0e0e0;
            color: #212121;
            padding: 8px 16px;
            border: 1px solid #bdbdbd;
            border-bottom: none;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }

        QTabBar::tab:selected {
            background-color: #ffffff;
            font-weight: bold;
        }

        QCheckBox, QRadioButton {
            color: #212121;
        }

        QScrollBar:vertical {
            border: none;
            background-color: #f5f5f5;
            width: 12px;
        }

        QScrollBar::handle:vertical {
            background-color: #bdbdbd;
            border-radius: 6px;
            min-height: 20px;
        }

        QScrollBar::handle:vertical:hover {
            background-color: #9e9e9e;
        }
        """

    @staticmethod
    def get_dark_stylesheet():
        """Returns the dark mode stylesheet."""
        return """
        /* Dark Mode */
        QMainWindow, QDialog, QWidget {
            background-color: #1a1a1a;
            color: #e8e8e8;
        }

        QMenuBar {
            background-color: #2a2a2a;
            color: #e8e8e8;
            border-bottom: 1px solid #404040;
        }

        QMenuBar::item {
            background-color: transparent;
            padding: 5px 10px;
        }

        QMenuBar::item:selected {
            background-color: #404040;
        }

        QMenu {
            background-color: #2a2a2a;
            color: #e8e8e8;
            border: 1px solid #505050;
        }

        QMenu::item {
            padding: 5px 20px;
        }

        QMenu::item:selected {
            background-color: #1976D2;
            color: white;
        }

        QMenu::separator {
            height: 1px;
            background-color: #505050;
            margin: 5px 0;
        }

        QPushButton {
            background-color: #303030;
            color: #e8e8e8;
            border: 1px solid #505050;
            border-radius: 3px;
            padding: 5px 15px;
        }

        QPushButton:hover {
            background-color: #404040;
            border-color: #1976D2;
        }

        QPushButton:pressed {
            background-color: #1976D2;
            color: white;
        }

        QPushButton:disabled {
            background-color: #252525;
            color: #707070;
            border-color: #404040;
        }

        QLineEdit, QTextEdit, QPlainTextEdit {
            background-color: #2a2a2a;
            color: #e8e8e8;
            border: 1px solid #505050;
            border-radius: 3px;
            padding: 3px;
            selection-background-color: #1976D2;
        }

        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
            border-color: #1976D2;
        }

        QSpinBox, QDoubleSpinBox {
            background-color: #2a2a2a;
            color: #e8e8e8;
            border: 1px solid #505050;
            border-radius: 3px;
            padding: 3px;
        }

        QSpinBox:focus, QDoubleSpinBox:focus {
            border-color: #1976D2;
        }

        QSpinBox::up-button, QDoubleSpinBox::up-button {
            background-color: #404040;
            border-left: 1px solid #505050;
        }

        QSpinBox::down-button, QDoubleSpinBox::down-button {
            background-color: #404040;
            border-left: 1px solid #505050;
        }

        QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
        QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
            background-color: #505050;
        }

        QComboBox {
            background-color: #2a2a2a;
            color: #e8e8e8;
            border: 1px solid #505050;
            border-radius: 3px;
            padding: 3px 5px;
        }

        QComboBox:focus {
            border-color: #1976D2;
        }

        QComboBox::drop-down {
            border: none;
            background-color: #404040;
        }

        QComboBox::down-arrow {
            image: none;
            border-left: 4px solid transparent;
            border-right: 4px solid transparent;
            border-top: 4px solid #d0d0d0;
            margin-right: 5px;
        }

        QComboBox QAbstractItemView {
            background-color: #2a2a2a;
            color: #e8e8e8;
            selection-background-color: #1976D2;
            border: 1px solid #505050;
        }

        QGroupBox {
            border: 1px solid #505050;
            border-radius: 5px;
            margin-top: 10px;
            font-weight: bold;
            color: #e8e8e8;
        }

        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 0 5px;
            background-color: #1a1a1a;
        }

        QTableWidget {
            background-color: #2a2a2a;
            alternate-background-color: #303030;
            gridline-color: #505050;
            color: #e8e8e8;
        }

        QTableWidget::item {
            padding: 5px;
            background-color: #2a2a2a;
            color: #e8e8e8;
        }

        QTableWidget::item:alternate {
            background-color: #303030;
        }

        QTableWidget::item:selected {
            background-color: #1976D2;
            color: #ffffff;
        }

        QHeaderView::section {
            background-color: #404040;
            color: #f0f0f0;
            padding: 5px;
            border: none;
            border-right: 1px solid #505050;
            border-bottom: 1px solid #505050;
            font-weight: bold;
        }

        QStatusBar {
            background-color: #2a2a2a;
            color: #e8e8e8;
            border-top: 1px solid #505050;
        }

        QTabWidget::pane {
            border: 1px solid #505050;
            background-color: #1a1a1a;
        }

        QTabBar::tab {
            background-color: #303030;
            color: #e8e8e8;
            padding: 8px 16px;
            border: 1px solid #505050;
            border-bottom: none;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }

        QTabBar::tab:selected {
            background-color: #1a1a1a;
            font-weight: bold;
        }

        QTabBar::tab:hover {
            background-color: #404040;
        }

        QCheckBox, QRadioButton {
            color: #e8e8e8;
        }

        QCheckBox::indicator, QRadioButton::indicator {
            width: 18px;
            height: 18px;
            border: 1px solid #505050;
            border-radius: 3px;
            background-color: #2a2a2a;
        }

        QCheckBox::indicator:checked, QRadioButton::indicator:checked {
            background-color: #1976D2;
            border-color: #1976D2;
        }

        QCheckBox::indicator:hover, QRadioButton::indicator:hover {
            border-color: #1976D2;
        }

        QScrollBar:vertical {
            border: none;
            background-color: #202020;
            width: 12px;
        }

        QScrollBar::handle:vertical {
            background-color: #505050;
            border-radius: 6px;
            min-height: 20px;
        }

        QScrollBar::handle:vertical:hover {
            background-color: #606060;
        }

        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }

        QScrollBar:horizontal {
            border: none;
            background-color: #202020;
            height: 12px;
        }

        QScrollBar::handle:horizontal {
            background-color: #505050;
            border-radius: 6px;
            min-width: 20px;
        }

        QScrollBar::handle:horizontal:hover {
            background-color: #606060;
        }

        QLabel {
            color: #e8e8e8;
        }

        QMessageBox {
            background-color: #1a1a1a;
            color: #e8e8e8;
        }

        QMessageBox QPushButton {
            min-width: 80px;
        }

        /* Toolbar spacing */
        QToolBar {
            background-color: #2a2a2a;
            border: none;
            spacing: 5px;
        }

        QToolButton {
            background-color: transparent;
            color: #e8e8e8;
            border: none;
            padding: 5px;
        }

        QToolButton:hover {
            background-color: #404040;
            border-radius: 3px;
        }
        """

    @staticmethod
    def get_matplotlib_dark_params():
        """Returns matplotlib parameters for dark mode."""
        return {
            'figure.facecolor': '#1a1a1a',
            'axes.facecolor': '#242424',
            'axes.edgecolor': '#b0b0b0',
            'axes.labelcolor': '#e8e8e8',
            'xtick.color': '#d0d0d0',
            'ytick.color': '#d0d0d0',
            'text.color': '#e8e8e8',
            'grid.color': '#505050',
            'legend.facecolor': '#2a2a2a',
            'legend.edgecolor': '#606060',
        }

    @staticmethod
    def get_matplotlib_light_params():
        """Returns matplotlib parameters for light mode."""
        return {
            'figure.facecolor': 'white',
            'axes.facecolor': 'white',
            'axes.edgecolor': 'black',
            'axes.labelcolor': 'black',
            'xtick.color': 'black',
            'ytick.color': 'black',
            'text.color': 'black',
            'grid.color': '#cccccc',
            'legend.facecolor': 'white',
            'legend.edgecolor': 'black',
        }
