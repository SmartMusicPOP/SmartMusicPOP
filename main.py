import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFileDialog

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SmartMusicPOP")
        self.resize(600, 200)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)

        # Directory selection
        dir_layout = QHBoxLayout()
        self.dir_label = QLabel("No directory selected")
        dir_button = QPushButton("Select Music Directory")
        dir_button.clicked.connect(self.select_directory)
        dir_layout.addWidget(self.dir_label)
        dir_layout.addWidget(dir_button)
        layout.addLayout(dir_layout)

        # Scan button
        scan_button = QPushButton("Scan Music")
        scan_button.clicked.connect(self.scan_music)
        layout.addWidget(scan_button)

    def select_directory(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Music Directory")
        if dir_path:
            self.dir_label.setText(dir_path)

    def identify_song(self, file_path):
        import json

        api_token = 'd2629553a781372338b41536a5363691' # Replace with your AudD API token
        url = "https://api.audd.io/"

        command = f'curl -F "file=@{file_path}" -F "api_token={api_token}" {url}'

        try:
            result = self.run_shell_command(command)
            response_json = json.loads(result)
            if response_json['result']:
                return response_json['result']
            else:
                return None
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error identifying song: {e}")
            return None

    def scan_music(self):
        from pathlib import Path
        import os
        import soundfile as sf
        from pydub import AudioSegment
        from PyQt6.QtWidgets import QMessageBox

        dir_path = self.dir_label.text()
        if dir_path == "No directory selected":
            return

        processed_files_path = Path(__file__).parent / 'processed_files.txt'

        processed_files = set()
        if processed_files_path.exists():
            with open(processed_files_path, 'r', encoding='utf-8') as f:
                processed_files = set(f.read().splitlines())

        music_files = []
        for file in Path(dir_path).rglob('*'):
            if file.suffix.lower() in ('.mp3', '.flac', '.wav'):
                music_files.append(file)
        
        tmp_dir = Path(__file__).parent / 'tmp'
        if not tmp_dir.exists():
            tmp_dir.mkdir()

        for file_path in music_files:
            if str(file_path) in processed_files:
                print(f"Skipping already processed file: {file_path}")
                continue

            try:
                print(f"Processing file: {file_path}")
                if not os.path.exists(file_path):
                    print(f"File not found: {file_path}")
                    continue
                
                audio = AudioSegment.from_file(file_path)
                clip = audio[:15000] # 15 seconds
                clip_path = tmp_dir / f"clip_{file_path.name}"
                clip.export(clip_path, format="mp3")

                # Identify the song using web_fetch
                print(f"Identifying song from clip: {clip_path}")
                metadata = self.identify_song(clip_path)
                print(f"Metadata: {metadata}")

                processed_files.add(str(file_path))
                with open(processed_files_path, 'a', encoding='utf-8') as f:
                    f.write(str(file_path) + '\n')

            except Exception as e:
                print(f"Error processing {file_path}: {e}")
        
        QMessageBox.information(self, "Scan Complete", "Music scan and processing is complete.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
