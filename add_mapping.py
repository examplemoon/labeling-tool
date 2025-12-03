"""
키워드 매핑 추가 도구
한글-영어 키워드 매핑을 keyword_mapping.csv에 추가합니다.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import csv
from pathlib import Path


class MappingTool:
    def __init__(self, root):
        self.root = root
        self.root.title("🔄 키워드 매핑 추가")
        self.root.geometry("500x400")
        self.root.configure(bg='#1a1a2e')
        
        self.mapping_file = Path(__file__).parent / "keyword_mapping.csv"
        self.mappings = {}
        self.load_mappings()
        
        self.create_widgets()
        
    def load_mappings(self):
        """기존 매핑 로드"""
        if self.mapping_file.exists():
            try:
                with open(self.mapping_file, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        ko = row.get('한글', '').strip()
                        en = row.get('영어', '').strip()
                        if ko and en:
                            self.mappings[ko] = en
            except Exception as e:
                print(f"로드 실패: {e}")
                
    def create_widgets(self):
        # 제목
        tk.Label(
            self.root,
            text="🔄 키워드 매핑 추가",
            font=('맑은 고딕', 16, 'bold'),
            fg='#e94560',
            bg='#1a1a2e'
        ).pack(pady=20)
        
        # 입력 프레임
        input_frame = tk.Frame(self.root, bg='#16213e', padx=20, pady=20)
        input_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # 한글 입력
        tk.Label(
            input_frame,
            text="한글:",
            font=('맑은 고딕', 11),
            fg='white',
            bg='#16213e'
        ).grid(row=0, column=0, padx=10, pady=10, sticky='e')
        
        self.ko_entry = tk.Entry(
            input_frame,
            font=('맑은 고딕', 12),
            bg='#2a2a4e',
            fg='white',
            insertbackground='white',
            width=25
        )
        self.ko_entry.grid(row=0, column=1, padx=10, pady=10)
        self.ko_entry.bind('<Return>', lambda e: self.en_entry.focus())
        
        # 영어 입력
        tk.Label(
            input_frame,
            text="영어:",
            font=('맑은 고딕', 11),
            fg='white',
            bg='#16213e'
        ).grid(row=1, column=0, padx=10, pady=10, sticky='e')
        
        self.en_entry = tk.Entry(
            input_frame,
            font=('맑은 고딕', 12),
            bg='#2a2a4e',
            fg='white',
            insertbackground='white',
            width=25
        )
        self.en_entry.grid(row=1, column=1, padx=10, pady=10)
        self.en_entry.bind('<Return>', lambda e: self.add_mapping())
        
        # 추가 버튼
        add_btn = tk.Button(
            self.root,
            text="➕ 매핑 추가",
            font=('맑은 고딕', 12, 'bold'),
            fg='white',
            bg='#00b894',
            activebackground='#00a085',
            padx=30,
            pady=10,
            command=self.add_mapping
        )
        add_btn.pack(pady=20)
        
        # 현재 매핑 수
        self.count_label = tk.Label(
            self.root,
            text=f"현재 등록된 매핑: {len(self.mappings)}개",
            font=('맑은 고딕', 10),
            fg='#a0a0a0',
            bg='#1a1a2e'
        )
        self.count_label.pack()
        
        # 상태 메시지
        self.status_label = tk.Label(
            self.root,
            text="한글과 영어를 입력하고 Enter 또는 버튼을 클릭하세요",
            font=('맑은 고딕', 10),
            fg='#a0a0a0',
            bg='#1a1a2e'
        )
        self.status_label.pack(pady=10)
        
        # 최근 추가 목록
        recent_frame = tk.Frame(self.root, bg='#1a1a2e')
        recent_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tk.Label(
            recent_frame,
            text="최근 추가된 매핑:",
            font=('맑은 고딕', 10, 'bold'),
            fg='#e94560',
            bg='#1a1a2e'
        ).pack(anchor='w')
        
        self.recent_listbox = tk.Listbox(
            recent_frame,
            font=('맑은 고딕', 10),
            bg='#2a2a4e',
            fg='white',
            height=5
        )
        self.recent_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        
    def add_mapping(self):
        ko = self.ko_entry.get().strip()
        en = self.en_entry.get().strip()
        
        if not ko or not en:
            self.status_label.config(text="⚠️ 한글과 영어를 모두 입력하세요", fg='#e94560')
            return
        
        if ko in self.mappings:
            self.status_label.config(text=f"⚠️ '{ko}'는 이미 등록되어 있습니다 ({self.mappings[ko]})", fg='#fdcb6e')
            return
        
        # 메모리에 추가
        self.mappings[ko] = en
        
        # 파일에 추가
        try:
            with open(self.mapping_file, 'a', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([ko, en])
            
            # UI 업데이트
            self.recent_listbox.insert(0, f"{ko} → {en}")
            self.count_label.config(text=f"현재 등록된 매핑: {len(self.mappings)}개")
            self.status_label.config(text=f"✅ 추가됨: {ko} → {en}", fg='#00b894')
            
            # 입력 필드 초기화
            self.ko_entry.delete(0, tk.END)
            self.en_entry.delete(0, tk.END)
            self.ko_entry.focus()
            
        except Exception as e:
            self.status_label.config(text=f"⚠️ 저장 실패: {e}", fg='#e94560')


def main():
    root = tk.Tk()
    app = MappingTool(root)
    root.mainloop()


if __name__ == "__main__":
    main()



