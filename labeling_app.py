"""
CSV 라벨링 툴 - Tkinter 기반
영상 메타데이터를 편리하게 라벨링할 수 있는 GUI 도구
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import csv
from pathlib import Path
import os
import copy

# ============================================
# 라벨링 옵션 정의
# ============================================

LABEL_OPTIONS = {
    "에디토리얼 여부": {
        "values": ["none", "editorial"],
        "display": {
            "none": "없음",
            "editorial": "Editorial (에디토리얼)"
        }
    },
    "MotionProperty": {
        "values": ["2d-animation", "3d-animation", "alpha-channel", "looped", "other"],
        "display": {
            "2d-animation": "2D Animation (2D 애니메이션)",
            "3d-animation": "3D Animation (3D 애니메이션)",
            "alpha-channel": "Alpha Channel (알파채널)",
            "looped": "Looped (루프)",
            "other": "Other (기타)"
        }
    },
    "촬영 기법": {
        "values": ["", "aerial", "timelapse", "slow-motion", "handheld", "tripod"],
        "display": {
            "": "없음",
            "aerial": "Aerial (항공촬영)",
            "timelapse": "Timelapse (타임랩스)",
            "slow-motion": "Slow motion (슬로우모션)",
            "handheld": "Handheld (핸드헬드)",
            "tripod": "Tripod (트라이포드)"
        }
    },
    "촬영 구도": {
        "values": ["", "extreme-close-up", "close-up", "medium-shot", "long-shot"],
        "display": {
            "": "없음",
            "extreme-close-up": "Extreme Close Up (익스트림 클로즈업)",
            "close-up": "Close Up (클로즈업)",
            "medium-shot": "Medium Shot (미디엄샷)",
            "long-shot": "Long Shot (롱샷)"
        }
    },
    "연령": {
        "values": ["baby", "child", "teenager", "adult", "elderly"],
        "display": {
            "baby": "Baby (아기)",
            "child": "Child (어린이)",
            "teenager": "Teenager (청소년)",
            "adult": "Adult (어른)",
            "elderly": "Elderly (노인)"
        }
    },
    "인종": {
        "values": ["asian", "black", "caucasian", "hispanic-and-latin", "middle-eastern-and-indian"],
        "display": {
            "asian": "Asian (아시아인)",
            "black": "Black (흑인)",
            "caucasian": "Caucasian (백인)",
            "hispanic-and-latin": "Hispanic & Latin (라틴)",
            "middle-eastern-and-indian": "Middle Eastern & Indian (중동 & 인도)"
        }
    },
    "성별": {
        "values": ["male", "female", "male-and-female"],
        "display": {
            "male": "Male (남성)",
            "female": "Female (여성)",
            "male-and-female": "Male & Female (남성 & 여성)"
        }
    },
    "장소": {
        "values": ["", "indoor", "outdoor"],
        "display": {
            "": "없음",
            "indoor": "Indoor (실내)",
            "outdoor": "Outdoor (실외)"
        }
    }
}

# 라디오 버튼 필드 (하나만 선택)
RADIO_FIELDS = ["에디토리얼 여부", "장소", "촬영 기법", "촬영 구도"]

# 체크박스 필드 (다중 선택)
CHECKBOX_FIELDS = ["연령", "인종"]

# Theme 옵션
THEME_OPTIONS = {
    "values": [
        "agriculture", "animal-and-wildlife", "beauty", "business", "culture",
        "education", "food-and-drink", "holidays", "industry", "lifestyle",
        "medical-and-health", "nature", "religion", "science", "sports-and-fitness",
        "technology", "transportation", "travel", "urban", "other"
    ],
    "display": {
        "agriculture": "agriculture (농업)",
        "animal-and-wildlife": "animal-and-wildlife (동물/야생)",
        "beauty": "beauty (뷰티)",
        "business": "business (비즈니스)",
        "culture": "culture (문화)",
        "education": "education (교육)",
        "food-and-drink": "food-and-drink (음식/음료)",
        "holidays": "holidays (휴일)",
        "industry": "industry (산업)",
        "lifestyle": "lifestyle (일상)",
        "medical-and-health": "medical-and-health (의료/건강)",
        "nature": "nature (자연)",
        "religion": "religion (종교)",
        "science": "science (과학)",
        "sports-and-fitness": "sports-and-fitness (스포츠/피트니스)",
        "technology": "technology (기술)",
        "transportation": "transportation (교통)",
        "travel": "travel (여행)",
        "urban": "urban (도시)",
        "other": "other (기타)"
    }
}

# Theme -> SubTheme 매핑
THEME_SUBTHEME_MAP = {
    "agriculture": {
        "values": ["farm", "aquaculture", "beekeeping", "other"],
        "display": {
            "farm": "farm (농장)",
            "aquaculture": "aquaculture (수산업)",
            "beekeeping": "beekeeping (양봉)",
            "other": "other (기타)"
        }
    },
    "animal-and-wildlife": {
        "values": ["bird", "dog", "cat", "insect", "polar-animal", "underwater-animal", "wild-animal", "other"],
        "display": {
            "bird": "bird (조류)",
            "dog": "dog (강아지)",
            "cat": "cat (고양이)",
            "insect": "insect (곤충)",
            "polar-animal": "polar-animal (극지방 동물)",
            "underwater-animal": "underwater-animal (수중 동물)",
            "wild-animal": "wild-animal (야생 동물)",
            "other": "other (기타)"
        }
    },
    "beauty": {
        "values": ["texture", "skin", "hairstyle", "cosmetic", "other"],
        "display": {
            "texture": "texture (제형)",
            "skin": "skin (피부)",
            "hairstyle": "hairstyle (헤어스타일)",
            "cosmetic": "cosmetic (화장)",
            "other": "other (기타)"
        }
    },
    "business": {
        "values": ["presentation", "interview", "meeting", "finance", "work", "businessman", "other"],
        "display": {
            "presentation": "presentation (발표)",
            "interview": "interview (인터뷰)",
            "meeting": "meeting (회의)",
            "finance": "finance (금융)",
            "work": "work (일)",
            "businessman": "businessman (회사원)",
            "other": "other (기타)"
        }
    },
    "culture": {
        "values": ["k-pop", "korean-tradition", "performance", "other"],
        "display": {
            "k-pop": "k-pop (케이팝)",
            "korean-tradition": "korean-tradition (한국 전통)",
            "performance": "performance (공연)",
            "other": "other (기타)"
        }
    },
    "education": {
        "values": ["class", "study", "exam", "kindergarten", "graduation", "school-violence", "school-commute", "school", "other"],
        "display": {
            "class": "class (수업)",
            "study": "study (공부)",
            "exam": "exam (시험)",
            "kindergarten": "kindergarten (유치원)",
            "graduation": "graduation (졸업)",
            "school-violence": "school-violence (학교 폭력)",
            "school-commute": "school-commute (등하교)",
            "school": "school (캠퍼스)",
            "other": "other (기타)"
        }
    },
    "food-and-drink": {
        "values": ["meal", "korean-food", "western-food", "japanese-food", "chinese-food", "food-factory", 
                   "cooking", "street-food", "dessert", "dairy", "meat", "vegetables", "seafood", 
                   "fastfood", "fruit", "alcohol", "tea", "coffee", "other"],
        "display": {
            "meal": "meal (식사)",
            "korean-food": "korean-food (한식)",
            "western-food": "western-food (서양식)",
            "japanese-food": "japanese-food (일식)",
            "chinese-food": "chinese-food (중식)",
            "food-factory": "food-factory (식품 공장)",
            "cooking": "cooking (요리)",
            "street-food": "street-food (길거리 음식)",
            "dessert": "dessert (디저트)",
            "dairy": "dairy (유제품)",
            "meat": "meat (고기)",
            "vegetables": "vegetables (채소)",
            "seafood": "seafood (해산물)",
            "fastfood": "fastfood (패스트푸드)",
            "fruit": "fruit (과일)",
            "alcohol": "alcohol (술)",
            "tea": "tea (차)",
            "coffee": "coffee (커피)",
            "other": "other (기타)"
        }
    },
    "holidays": {
        "values": ["national-holiday", "traditional-holiday", "buddha's-birthday", "christmas", "party", "other"],
        "display": {
            "national-holiday": "national-holiday (국경일)",
            "traditional-holiday": "traditional-holiday (명절)",
            "buddha's-birthday": "buddha's-birthday (석가탄신일)",
            "christmas": "christmas (크리스마스)",
            "party": "party (파티)",
            "other": "other (기타)"
        }
    },
    "industry": {
        "values": ["construction", "solar-power-plant", "wind-power-plant", "cargo", "factory", "other"],
        "display": {
            "construction": "construction (건설)",
            "solar-power-plant": "solar-power-plant (태양광)",
            "wind-power-plant": "wind-power-plant (풍력 발전소)",
            "cargo": "cargo (화물)",
            "factory": "factory (공장)",
            "other": "other (기타)"
        }
    },
    "lifestyle": {
        "values": ["shopping", "payment", "marriage", "bullying", "waking-up", "fight", "conversation",
                   "sleep", "leisure", "delivery", "achieve", "family", "friend", "couple", "emotion",
                   "senior", "child", "baby", "other"],
        "display": {
            "shopping": "shopping (쇼핑)",
            "payment": "payment (결제)",
            "marriage": "marriage (결혼)",
            "bullying": "bullying (괴롭힘)",
            "waking-up": "waking-up (기상)",
            "fight": "fight (다툼)",
            "conversation": "conversation (대화)",
            "sleep": "sleep (취침)",
            "leisure": "leisure (휴식)",
            "delivery": "delivery (배달)",
            "achieve": "achieve (성취)",
            "family": "family (가족)",
            "friend": "friend (친구)",
            "couple": "couple (커플)",
            "emotion": "emotion (감정)",
            "senior": "senior (시니어)",
            "child": "child (어린이)",
            "baby": "baby (아기)",
            "other": "other (기타)"
        }
    },
    "medical-and-health": {
        "values": ["surgery", "diet", "medicine", "research", "doctor", "nurse", "patient", "hospital", "pharmacy", "other"],
        "display": {
            "surgery": "surgery (수술)",
            "diet": "diet (다이어트)",
            "medicine": "medicine (약)",
            "research": "research (연구)",
            "doctor": "doctor (의사)",
            "nurse": "nurse (간호사)",
            "patient": "patient (환자)",
            "hospital": "hospital (병원)",
            "pharmacy": "pharmacy (약국)",
            "other": "other (기타)"
        }
    },
    "nature": {
        "values": ["sunset", "mountain", "sea", "sky", "river", "lake", "water", "waterfall", 
                   "rain", "tree", "flower", "plant", "desert", "disaster", "other"],
        "display": {
            "sunset": "sunset (노을)",
            "mountain": "mountain (산)",
            "sea": "sea (바다)",
            "sky": "sky (하늘)",
            "river": "river (강)",
            "lake": "lake (호수)",
            "water": "water (물)",
            "waterfall": "waterfall (폭포)",
            "rain": "rain (비)",
            "tree": "tree (나무)",
            "flower": "flower (꽃)",
            "plant": "plant (식물)",
            "desert": "desert (사막)",
            "disaster": "disaster (자연 재해)",
            "other": "other (기타)"
        }
    },
    "religion": {
        "values": ["pray", "christianity", "buddhism", "catholicism", "islam", "other"],
        "display": {
            "pray": "pray (기도)",
            "christianity": "christianity (기독교)",
            "buddhism": "buddhism (불교)",
            "catholicism": "catholicism (천주교)",
            "islam": "islam (이슬람교)",
            "other": "other (기타)"
        }
    },
    "science": {
        "values": ["biotechnology", "space", "laboratory", "other"],
        "display": {
            "biotechnology": "biotechnology (생명공학)",
            "space": "space (우주)",
            "laboratory": "laboratory (실험실)",
            "other": "other (기타)"
        }
    },
    "sports-and-fitness": {
        "values": ["golf", "basketball", "hiking", "ballet", "volleyball", "swimming", "water-activities",
                   "baseball", "yoga", "jogging", "soccer", "tennis", "paragliding", "pilates", "fitness-center", "other"],
        "display": {
            "golf": "golf (골프)",
            "basketball": "basketball (농구)",
            "hiking": "hiking (등산)",
            "ballet": "ballet (발레)",
            "volleyball": "volleyball (배구)",
            "swimming": "swimming (수영)",
            "water-activities": "water-activities (수상 액티비티)",
            "baseball": "baseball (야구)",
            "yoga": "yoga (요가)",
            "jogging": "jogging (조깅)",
            "soccer": "soccer (축구)",
            "tennis": "tennis (테니스)",
            "paragliding": "paragliding (패러글라이딩)",
            "pilates": "pilates (필라테스)",
            "fitness-center": "fitness-center (헬스장)",
            "other": "other (기타)"
        }
    },
    "technology": {
        "values": ["virtual-reality", "game", "smartphone", "digital-device", "robot", "artificial-intelligence",
                   "big-data", "semiconductor", "programming", "cybersecurity", "video-shooting", "other"],
        "display": {
            "virtual-reality": "virtual-reality (가상현실)",
            "game": "game (게임)",
            "smartphone": "smartphone (스마트폰)",
            "digital-device": "digital-device (디지털 기기)",
            "robot": "robot (로봇)",
            "artificial-intelligence": "artificial-intelligence (인공지능)",
            "big-data": "big-data (빅데이터)",
            "semiconductor": "semiconductor (반도체)",
            "programming": "programming (프로그래밍)",
            "cybersecurity": "cybersecurity (사이버 보안)",
            "video-shooting": "video-shooting (영상 촬영)",
            "other": "other (기타)"
        }
    },
    "transportation": {
        "values": ["driving", "road", "crosswalk", "taxi", "bus", "train", "ship", "other"],
        "display": {
            "driving": "driving (운전)",
            "road": "road (도로)",
            "crosswalk": "crosswalk (횡단보도)",
            "taxi": "taxi (택시)",
            "bus": "bus (버스)",
            "train": "train (기차)",
            "ship": "ship (배)",
            "other": "other (기타)"
        }
    },
    "travel": {
        "values": ["landmark", "camping", "airport", "airplane", "traveller", "terminal", 
                   "traditional-korean-house", "hotel-vacation", "yacht", "recreation", "other"],
        "display": {
            "landmark": "landmark (랜드마크)",
            "camping": "camping (캠핑)",
            "airport": "airport (공항)",
            "airplane": "airplane (비행기)",
            "traveller": "traveller (여행자)",
            "terminal": "terminal (터미널)",
            "traditional-korean-house": "traditional-korean-house (한옥)",
            "hotel-vacation": "hotel-vacation (호캉스)",
            "yacht": "yacht (요트)",
            "recreation": "recreation (휴양)",
            "other": "other (기타)"
        }
    },
    "urban": {
        "values": ["fireworks", "nightscape", "cityscape", "city-pollution", "building", "other"],
        "display": {
            "fireworks": "fireworks (불꽃놀이)",
            "nightscape": "nightscape (야경)",
            "cityscape": "cityscape (도시 전경)",
            "city-pollution": "city-pollution (도시 오염)",
            "building": "building (건물)",
            "other": "other (기타)"
        }
    },
    "other": {
        "values": ["other"],
        "display": {
            "other": "other (기타)"
        }
    }
}

# Theme 필드들에 옵션 적용
for theme_field in ["Theme 1", "Theme 2", "Theme 3"]:
    LABEL_OPTIONS[theme_field] = THEME_OPTIONS


class LabelingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🏷️ CSV 라벨링 툴")
        self.root.geometry("1400x900")
        self.root.configure(bg='#1a1a2e')
        
        # 데이터 관련 변수
        self.data = []
        self.headers = []
        self.current_index = 0
        self.file_path = None
        self.modified = False
        self.entries = {}
        self.display_to_value = {}
        self.value_to_display = {}
        
        # Theme-SubTheme 연동
        self.theme_combos = {}
        self.subtheme_combo = None
        
        # Undo/Redo 스택
        self.undo_stack = []
        self.redo_stack = []
        self.max_undo = 50
        
        # 키워드 매핑 (한글 -> 영어)
        self.keyword_mapping = {}
        self.load_keyword_mapping()
        
        # 스타일 설정
        self.setup_styles()
        
        # UI 구성
        self.create_widgets()
        
        # 단축키 바인딩
        self.root.bind('<Control-s>', lambda e: self.save_file())
        self.root.bind('<Control-Left>', lambda e: self.prev_row())
        self.root.bind('<Control-Right>', lambda e: self.next_row())
        self.root.bind('<Control-o>', lambda e: self.open_file())
        self.root.bind('<Up>', lambda e: self.prev_tab())
        self.root.bind('<Down>', lambda e: self.next_tab())
        self.root.bind('<Control-z>', lambda e: self.undo())
        self.root.bind('<Control-Z>', lambda e: self.undo())
        self.root.bind('<Control-Shift-z>', lambda e: self.redo())
        self.root.bind('<Control-Shift-Z>', lambda e: self.redo())
        
    def load_keyword_mapping(self):
        """키워드 매핑 CSV 로드"""
        mapping_file = Path(__file__).parent / "keyword_mapping.csv"
        if mapping_file.exists():
            try:
                with open(mapping_file, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        ko = row.get('한글', '').strip()
                        en = row.get('영어', '').strip()
                        if ko and en:
                            self.keyword_mapping[ko] = en
            except Exception as e:
                print(f"키워드 매핑 로드 실패: {e}")
    
    def reload_keyword_mapping(self):
        """키워드 매핑 새로고침"""
        self.keyword_mapping = {}
        self.load_keyword_mapping()
        count = len(self.keyword_mapping)
        self.update_status(f"✅ 키워드 매핑 새로고침 완료! ({count}개 로드됨)")
    
                
    def save_state_for_undo(self):
        """현재 상태를 Undo 스택에 저장"""
        if not self.data:
            return
        state = {
            'index': self.current_index,
            'row': copy.deepcopy(self.data[self.current_index])
        }
        self.undo_stack.append(state)
        if len(self.undo_stack) > self.max_undo:
            self.undo_stack.pop(0)
        self.redo_stack.clear()
        
    def undo(self):
        """되돌리기"""
        if not self.undo_stack:
            self.update_status("⚠️ 되돌릴 내용이 없습니다.")
            return
            
        if self.data:
            current_state = {
                'index': self.current_index,
                'row': copy.deepcopy(self.data[self.current_index])
            }
            self.redo_stack.append(current_state)
        
        state = self.undo_stack.pop()
        idx = state['index']
        self.data[idx] = state['row']
        
        if idx == self.current_index:
            self.display_current_row()
        
        self.update_status("↩️ 되돌리기 완료")
        
    def redo(self):
        """다시 실행"""
        if not self.redo_stack:
            self.update_status("⚠️ 다시 실행할 내용이 없습니다.")
            return
            
        if self.data:
            current_state = {
                'index': self.current_index,
                'row': copy.deepcopy(self.data[self.current_index])
            }
            self.undo_stack.append(current_state)
        
        state = self.redo_stack.pop()
        idx = state['index']
        self.data[idx] = state['row']
        
        if idx == self.current_index:
            self.display_current_row()
        
        self.update_status("↪️ 다시 실행 완료")
        
    def setup_styles(self):
        """ttk 스타일 설정"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TButton',
            background='#e94560',
            foreground='white',
            padding=(15, 8),
            font=('맑은 고딕', 10, 'bold')
        )
        style.map('TButton',
            background=[('active', '#c73e54'), ('pressed', '#a03348')]
        )
        
        style.configure('Nav.TButton',
            background='#16213e',
            foreground='white',
            padding=(20, 10),
            font=('맑은 고딕', 11, 'bold')
        )
        style.map('Nav.TButton',
            background=[('active', '#0f3460'), ('pressed', '#0a2540')]
        )
        
        style.configure('Save.TButton',
            background='#00b894',
            foreground='white',
            padding=(20, 10),
            font=('맑은 고딕', 11, 'bold')
        )
        style.map('Save.TButton',
            background=[('active', '#00a085'), ('pressed', '#008f76')]
        )
        
        style.configure('Convert.TButton',
            background='#6c5ce7',
            foreground='white',
            padding=(8, 4),
            font=('맑은 고딕', 9, 'bold')
        )
        style.map('Convert.TButton',
            background=[('active', '#5b4cdb'), ('pressed', '#4a3bc9')]
        )
        
        style.configure('TLabel',
            background='#1a1a2e',
            foreground='#e94560',
            font=('맑은 고딕', 9, 'bold')
        )
        
        style.configure('TFrame', background='#1a1a2e')
        style.configure('Card.TFrame', background='#16213e')
        
        style.configure('TNotebook', background='#1a1a2e')
        style.configure('TNotebook.Tab',
            background='#16213e',
            foreground='#a0a0a0',
            padding=(15, 8),
            font=('맑은 고딕', 9, 'bold')
        )
        style.map('TNotebook.Tab',
            background=[('selected', '#e94560')],
            foreground=[('selected', 'white')]
        )
        
        style.configure('TEntry',
            fieldbackground='#2a2a4e',
            foreground='white',
            padding=5
        )
        
        style.configure('TCombobox',
            fieldbackground='#2a2a4e',
            background='#16213e',
            foreground='white'
        )
        
    def create_widgets(self):
        """UI 위젯 생성"""
        main_container = ttk.Frame(self.root, style='TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.create_header(main_container)
        self.create_navigation(main_container)
        self.create_content_area(main_container)
        self.create_bottom_buttons(main_container)
        self.create_statusbar(main_container)
        
    def create_header(self, parent):
        """헤더 영역 생성"""
        header_frame = tk.Frame(parent, bg='#16213e', pady=15)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(
            header_frame,
            text="🏷️ CSV 라벨링 툴",
            font=('맑은 고딕', 20, 'bold'),
            fg='#e94560',
            bg='#16213e'
        )
        title_label.pack(side=tk.LEFT, padx=20)
        
        self.file_label = tk.Label(
            header_frame,
            text="파일을 선택해주세요",
            font=('맑은 고딕', 10),
            fg='#a0a0a0',
            bg='#16213e'
        )
        self.file_label.pack(side=tk.LEFT, padx=20)
        
        open_btn = ttk.Button(
            header_frame,
            text="📂 파일 열기",
            command=self.open_file,
            style='TButton'
        )
        open_btn.pack(side=tk.RIGHT, padx=10)
        
    def create_navigation(self, parent):
        """네비게이션 영역 생성"""
        nav_frame = ttk.Frame(parent, style='TFrame')
        nav_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.first_btn = ttk.Button(nav_frame, text="⏮ 처음", command=self.first_row, style='Nav.TButton')
        self.first_btn.pack(side=tk.LEFT, padx=5)
        
        self.prev_btn = ttk.Button(nav_frame, text="◀ 이전", command=self.prev_row, style='Nav.TButton')
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        self.position_label = tk.Label(nav_frame, text="0 / 0", font=('맑은 고딕', 16, 'bold'), fg='#e94560', bg='#1a1a2e')
        self.position_label.pack(side=tk.LEFT, padx=30)
        
        self.next_btn = ttk.Button(nav_frame, text="다음 ▶", command=self.next_row, style='Nav.TButton')
        self.next_btn.pack(side=tk.LEFT, padx=5)
        
        self.last_btn = ttk.Button(nav_frame, text="마지막 ⏭", command=self.last_row, style='Nav.TButton')
        self.last_btn.pack(side=tk.LEFT, padx=5)
        
        # 매핑 새로고침 버튼
        ttk.Button(nav_frame, text="🔄 매핑 새로고침", command=self.reload_keyword_mapping, style='TButton').pack(side=tk.RIGHT, padx=10)
        
        jump_frame = ttk.Frame(nav_frame, style='TFrame')
        jump_frame.pack(side=tk.RIGHT, padx=10)
        
        tk.Label(jump_frame, text="이동:", font=('맑은 고딕', 10), fg='#a0a0a0', bg='#1a1a2e').pack(side=tk.LEFT, padx=5)
        
        self.jump_entry = ttk.Entry(jump_frame, width=8)
        self.jump_entry.pack(side=tk.LEFT, padx=5)
        self.jump_entry.bind('<Return>', lambda e: self.jump_to_row())
        
        ttk.Button(jump_frame, text="이동", command=self.jump_to_row, style='TButton').pack(side=tk.LEFT, padx=5)
        
    def create_content_area(self, parent):
        """콘텐츠 영역 (탭) 생성"""
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        self.tab_frames = {}
        
    def prev_tab(self):
        """이전 탭으로 이동"""
        current = self.notebook.index(self.notebook.select())
        if current > 0:
            self.notebook.select(current - 1)
            
    def next_tab(self):
        """다음 탭으로 이동"""
        current = self.notebook.index(self.notebook.select())
        if current < self.notebook.index('end') - 1:
            self.notebook.select(current + 1)
        
    def setup_tabs_for_data(self):
        """데이터 로드 후 탭 설정"""
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
        
        self.tab_frames = {}
        self.entries = {}
        self.theme_combos = {}
        self.subtheme_combo = None
        self.keyword_entries = {}  # 키워드 개별 칸
        self.radio_vars = {}  # 라디오 버튼 (단일 선택)
        self.multi_select_vars = {}  # 체크박스 (다중 선택)
        
        col_groups = {
            "1️⃣ 제목 & 키워드": ["에디토리얼 여부", "Title", "Title ko",
                              "Keyword 1", "Keyword 1 ko", "Keyword 2", "Keyword 2 ko",
                              "Keyword 3", "Keyword 3 ko", "Keyword 4 en", "Keyword 4 ko"],
            "2️⃣ 인물 & 촬영": ["인원 수", "연령", "성별", "인종", "장소",
                            "촬영 기법", "촬영 구도", "MotionProperty"],
            "3️⃣ 테마": ["Theme 1", "Theme 2", "Theme 3", "Subtheme"],
            "4️⃣ 기본 정보": ["file name", "크리에이터명", "clip_external_id", "video_external_id",
                          "퀄리티 점수", "Collection"]
        }
        
        for group_name, group_cols in col_groups.items():
            available_cols = [c for c in group_cols if c in self.headers]
            if available_cols:
                if group_name == "3️⃣ 테마":
                    self.create_theme_tab(group_name, available_cols)
                elif group_name == "1️⃣ 제목 & 키워드":
                    self.create_title_keywords_tab(group_name, available_cols)
                else:
                    self.create_tab(group_name, available_cols)
        
        self.create_all_tab()
        self.create_table_tab()
        
    def get_option_info(self, col_name):
        """컬럼에 대한 옵션 정보 반환"""
        if col_name in LABEL_OPTIONS:
            return LABEL_OPTIONS[col_name]
        return None
    
    def convert_keyword(self, kw_num):
        """특정 키워드의 한글을 영어로 변환 (개별 칸 지원)"""
        if kw_num not in self.keyword_entries:
            self.update_status(f"⚠️ 키워드 {kw_num} 필드를 찾을 수 없습니다")
            return
        
        self.save_state_for_undo()
        
        ko_entries = self.keyword_entries[kw_num]['ko']
        en_entries = self.keyword_entries[kw_num]['en']
        
        converted = 0
        not_found = []
        
        for i, (ko_entry, en_entry) in enumerate(zip(ko_entries, en_entries)):
            ko_value = ko_entry.get().strip()
            if not ko_value:
                continue
            
            if ko_value in self.keyword_mapping:
                en_value = self.keyword_mapping[ko_value]
                en_entry.delete(0, tk.END)
                en_entry.insert(0, en_value)
                converted += 1
            else:
                en_entry.delete(0, tk.END)
                en_entry.insert(0, ko_value)  # 매핑 없으면 원본 유지
                not_found.append(ko_value)
        
        if not_found:
            self.update_status(f"✅ 키워드 {kw_num}: {converted}개 변환 (미등록: {', '.join(not_found)})")
        elif converted > 0:
            self.update_status(f"✅ 키워드 {kw_num}: {converted}개 변환 완료")
        else:
            self.update_status(f"⚠️ 키워드 {kw_num}: 변환할 한글이 없습니다")
    
    def create_title_keywords_tab(self, tab_name, columns):
        """제목 & 키워드 탭"""
        tab_frame = ttk.Frame(self.notebook, style='TFrame')
        self.notebook.add(tab_frame, text=tab_name)
        self.tab_frames[tab_name] = tab_frame
        
        # 스크롤
        canvas = tk.Canvas(tab_frame, bg='#1a1a2e', highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='TFrame')
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind("<MouseWheel>", on_mousewheel)
        tab_frame.bind("<MouseWheel>", on_mousewheel)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        row_num = 0
        
        # ========== 복붙 영역 ==========
        paste_frame = tk.Frame(scrollable_frame, bg='#0f3460', padx=15, pady=15)
        paste_frame.grid(row=row_num, column=0, columnspan=2, sticky='ew', padx=10, pady=10)
        row_num += 1
        
        tk.Label(paste_frame, text="📋 제목 붙여넣기 (Title EN [Tab] Title KO)", font=('맑은 고딕', 10, 'bold'), fg='#00b894', bg='#0f3460').grid(row=0, column=0, sticky='w', pady=(0, 5))
        
        self.title_paste_entry = tk.Entry(paste_frame, font=('맑은 고딕', 10), bg='#2a2a4e', fg='white', insertbackground='white', width=100)
        self.title_paste_entry.grid(row=1, column=0, sticky='ew', pady=(0, 10))
        self.title_paste_entry.bind('<Return>', self.on_title_paste)
        self.title_paste_entry.bind('<Control-v>', lambda e: self.root.after(10, self.on_title_paste))
        
        tk.Label(paste_frame, text="📋 키워드 붙여넣기 (KW1 EN [Tab] KW1 KO [Tab] KW2 EN [Tab] KW2 KO ...)", font=('맑은 고딕', 10, 'bold'), fg='#00b894', bg='#0f3460').grid(row=2, column=0, sticky='w', pady=(10, 5))
        
        self.keywords_paste_entry = tk.Entry(paste_frame, font=('맑은 고딕', 10), bg='#2a2a4e', fg='white', insertbackground='white', width=100)
        self.keywords_paste_entry.grid(row=3, column=0, sticky='ew')
        self.keywords_paste_entry.bind('<Return>', self.on_keywords_paste)
        self.keywords_paste_entry.bind('<Control-v>', lambda e: self.root.after(10, self.on_keywords_paste))
        
        paste_frame.grid_columnconfigure(0, weight=1)
        
        # ========== 에디토리얼 여부 ==========
        if "에디토리얼 여부" in columns:
            field_frame = tk.Frame(scrollable_frame, bg='#16213e', padx=10, pady=8)
            field_frame.grid(row=row_num, column=0, columnspan=2, padx=5, pady=5, sticky='ew')
            row_num += 1
            
            self.create_radio_field(field_frame, "에디토리얼 여부")
        
        # ========== Title ==========
        if "Title" in columns:
            field_frame = tk.Frame(scrollable_frame, bg='#16213e', padx=10, pady=8)
            field_frame.grid(row=row_num, column=0, padx=5, pady=5, sticky='nsew')
            
            tk.Label(field_frame, text="Title (EN)", font=('맑은 고딕', 9, 'bold'), fg='#e94560', bg='#16213e').pack(anchor='w')
            entry = self.create_entry_widget(field_frame, "Title", None)
            entry.pack(fill=tk.X, pady=(5, 0))
            self.entries["Title"] = entry
        
        if "Title ko" in columns:
            field_frame = tk.Frame(scrollable_frame, bg='#16213e', padx=10, pady=8)
            field_frame.grid(row=row_num, column=1, padx=5, pady=5, sticky='nsew')
            
            tk.Label(field_frame, text="Title (KO)", font=('맑은 고딕', 9, 'bold'), fg='#e94560', bg='#16213e').pack(anchor='w')
            entry = self.create_entry_widget(field_frame, "Title ko", None)
            entry.pack(fill=tk.X, pady=(5, 0))
            self.entries["Title ko"] = entry
        
        row_num += 1
        
        # ========== 키워드 1~4 (각각 5개 칸씩) ==========
        self.keyword_entries = {}  # {kw_num: {'ko': [entry1, ...], 'en': [entry1, ...]}}
        
        keyword_pairs = [
            (1, "Keyword 1", "Keyword 1 ko"),
            (2, "Keyword 2", "Keyword 2 ko"),
            (3, "Keyword 3", "Keyword 3 ko"),
            (4, "Keyword 4 en", "Keyword 4 ko")
        ]
        
        for kw_num, en_field, ko_field in keyword_pairs:
            if en_field not in columns and ko_field not in columns:
                continue
            
            # 키워드 프레임
            kw_frame = tk.Frame(scrollable_frame, bg='#1a3a5c', padx=10, pady=10)
            kw_frame.grid(row=row_num, column=0, columnspan=2, padx=5, pady=5, sticky='ew')
            row_num += 1
            
            # 라벨 + 변환 버튼
            header_frame = tk.Frame(kw_frame, bg='#1a3a5c')
            header_frame.grid(row=0, column=0, columnspan=10, sticky='ew', pady=(0, 8))
            
            tk.Label(header_frame, text=f"🔑 키워드 {kw_num}", font=('맑은 고딕', 10, 'bold'), fg='#fdcb6e', bg='#1a3a5c').pack(side=tk.LEFT)
            
            ttk.Button(
                header_frame,
                text="🔄 KO→EN 변환",
                command=lambda n=kw_num: self.convert_keyword(n),
                style='Convert.TButton'
            ).pack(side=tk.LEFT, padx=20)
            
            # 5개 칸 생성
            self.keyword_entries[kw_num] = {'ko': [], 'en': []}
            
            for i in range(5):
                # KO 칸
                ko_sub_frame = tk.Frame(kw_frame, bg='#1a3a5c')
                ko_sub_frame.grid(row=1, column=i*2, padx=2, pady=2)
                
                tk.Label(ko_sub_frame, text=f"KO{i+1}", font=('맑은 고딕', 8), fg='#a0a0a0', bg='#1a3a5c').pack()
                ko_entry = ttk.Entry(ko_sub_frame, width=12)
                ko_entry.pack()
                self.keyword_entries[kw_num]['ko'].append(ko_entry)
                
                # EN 칸
                en_sub_frame = tk.Frame(kw_frame, bg='#1a3a5c')
                en_sub_frame.grid(row=2, column=i*2, padx=2, pady=2)
                
                tk.Label(en_sub_frame, text=f"EN{i+1}", font=('맑은 고딕', 8), fg='#a0a0a0', bg='#1a3a5c').pack()
                en_entry = ttk.Entry(en_sub_frame, width=12)
                en_entry.pack()
                self.keyword_entries[kw_num]['en'].append(en_entry)
            
            # 숨겨진 통합 엔트리 (CSV 저장용)
            self.entries[en_field] = "MULTI"  # 마커
            self.entries[ko_field] = "MULTI"
        
        scrollable_frame.grid_columnconfigure(0, weight=1)
        scrollable_frame.grid_columnconfigure(1, weight=1)
        
    def on_title_paste(self, event=None):
        """제목 붙여넣기 처리"""
        text = self.title_paste_entry.get().strip()
        if not text:
            return
        
        self.save_state_for_undo()
        parts = text.split('\t')
        parts = [p.strip().strip('"').strip("'") for p in parts]
        
        if len(parts) >= 1 and "Title" in self.entries:
            entry = self.entries["Title"]
            if isinstance(entry, tk.Text):
                entry.delete('1.0', tk.END)
                entry.insert('1.0', parts[0])
            else:
                entry.delete(0, tk.END)
                entry.insert(0, parts[0])
                
        if len(parts) >= 2 and "Title ko" in self.entries:
            entry = self.entries["Title ko"]
            if isinstance(entry, tk.Text):
                entry.delete('1.0', tk.END)
                entry.insert('1.0', parts[1])
            else:
                entry.delete(0, tk.END)
                entry.insert(0, parts[1])
        
        self.title_paste_entry.delete(0, tk.END)
        self.update_status("✅ 제목이 입력되었습니다.")
        
    def on_keywords_paste(self, event=None):
        """키워드 붙여넣기 처리 (개별 칸에 분배)"""
        text = self.keywords_paste_entry.get().strip()
        if not text:
            return
        
        self.save_state_for_undo()
        parts = text.split('\t')
        parts = [p.strip().strip('"').strip("'") for p in parts]
        
        # 탭으로 구분된 순서: KW1_EN, KW1_KO, KW2_EN, KW2_KO, KW3_EN, KW3_KO, KW4_EN, KW4_KO
        keyword_order = [
            (1, 'en'), (1, 'ko'),
            (2, 'en'), (2, 'ko'),
            (3, 'en'), (3, 'ko'),
            (4, 'en'), (4, 'ko')
        ]
        
        for idx, (kw_num, lang) in enumerate(keyword_order):
            if idx >= len(parts):
                break
            if kw_num not in self.keyword_entries:
                continue
            
            # 쉼표로 분리된 개별 키워드
            keywords = [k.strip() for k in parts[idx].split(',') if k.strip()]
            
            # 각 칸에 입력
            entries = self.keyword_entries[kw_num][lang]
            for i, entry in enumerate(entries):
                entry.delete(0, tk.END)
                if i < len(keywords):
                    entry.insert(0, keywords[i])
        
        self.keywords_paste_entry.delete(0, tk.END)
        self.update_status("✅ 키워드가 입력되었습니다.")
    
    def create_theme_tab(self, tab_name, columns):
        """테마 탭"""
        tab_frame = ttk.Frame(self.notebook, style='TFrame')
        self.notebook.add(tab_frame, text=tab_name)
        self.tab_frames[tab_name] = tab_frame
        
        canvas = tk.Canvas(tab_frame, bg='#1a1a2e', highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='TFrame')
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind("<MouseWheel>", on_mousewheel)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        row_idx = 0
        
        for theme_col in ["Theme 1", "Theme 2", "Theme 3"]:
            if theme_col not in columns:
                continue
                
            field_frame = tk.Frame(scrollable_frame, bg='#16213e', padx=10, pady=8)
            field_frame.grid(row=row_idx // 2, column=row_idx % 2, padx=5, pady=5, sticky='nsew')
            
            tk.Label(field_frame, text=f"🔽 {theme_col}", font=('맑은 고딕', 9, 'bold'), fg='#e94560', bg='#16213e').pack(anchor='w')
            
            display_values = [""] + [THEME_OPTIONS["display"].get(v, v) for v in THEME_OPTIONS["values"]]
            
            for v in THEME_OPTIONS["values"]:
                disp = THEME_OPTIONS["display"].get(v, v)
                self.display_to_value[disp] = v
                self.value_to_display[v] = disp
            
            combo = ttk.Combobox(field_frame, values=display_values, width=40)
            combo.pack(fill=tk.X, pady=(5, 0))
            
            if theme_col == "Theme 1":
                combo.bind('<<ComboboxSelected>>', self.on_theme1_changed)
            
            self.entries[theme_col] = combo
            self.theme_combos[theme_col] = combo
            row_idx += 1
        
        if "Subtheme" in columns:
            field_frame = tk.Frame(scrollable_frame, bg='#16213e', padx=10, pady=8)
            field_frame.grid(row=row_idx // 2, column=row_idx % 2, padx=5, pady=5, sticky='nsew')
            
            tk.Label(field_frame, text="🔽 Subtheme (Theme 1 기반)", font=('맑은 고딕', 9, 'bold'), fg='#00b894', bg='#16213e').pack(anchor='w')
            
            self.subtheme_combo = ttk.Combobox(field_frame, values=[""], width=40)
            self.subtheme_combo.pack(fill=tk.X, pady=(5, 0))
            self.entries["Subtheme"] = self.subtheme_combo
        
        scrollable_frame.grid_columnconfigure(0, weight=1)
        scrollable_frame.grid_columnconfigure(1, weight=1)
        
    def on_theme1_changed(self, event=None):
        """Theme 1 변경 시 Subtheme 업데이트"""
        if not self.subtheme_combo:
            return
            
        theme1_combo = self.theme_combos.get("Theme 1")
        if not theme1_combo:
            return
            
        display_val = theme1_combo.get()
        theme_val = self.display_to_value.get(display_val, display_val)
        
        if theme_val in THEME_SUBTHEME_MAP:
            subtheme_info = THEME_SUBTHEME_MAP[theme_val]
            display_values = [""] + [subtheme_info["display"].get(v, v) for v in subtheme_info["values"]]
            
            for v in subtheme_info["values"]:
                disp = subtheme_info["display"].get(v, v)
                self.display_to_value[disp] = v
                self.value_to_display[v] = disp
            
            self.subtheme_combo['values'] = display_values
            self.subtheme_combo.set("")
        else:
            self.subtheme_combo['values'] = ["", "other (기타)"]
            self.subtheme_combo.set("")
        
    def create_tab(self, tab_name, columns):
        """일반 탭"""
        tab_frame = ttk.Frame(self.notebook, style='TFrame')
        self.notebook.add(tab_frame, text=tab_name)
        self.tab_frames[tab_name] = tab_frame
        
        canvas = tk.Canvas(tab_frame, bg='#1a1a2e', highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='TFrame')
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind("<MouseWheel>", on_mousewheel)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        row_num = 0
        col_idx = 0
        
        for col_name in columns:
            # 라디오 버튼 필드 (하나만 선택)
            if col_name in RADIO_FIELDS:
                # 이전 행 완료
                if col_idx != 0:
                    row_num += 1
                    col_idx = 0
                
                field_frame = tk.Frame(scrollable_frame, bg='#16213e', padx=10, pady=8)
                field_frame.grid(row=row_num, column=0, columnspan=2, padx=5, pady=5, sticky='ew')
                row_num += 1
                
                self.create_radio_field(field_frame, col_name)
            # 체크박스 필드 (다중 선택)
            elif col_name in CHECKBOX_FIELDS:
                # 이전 행 완료
                if col_idx != 0:
                    row_num += 1
                    col_idx = 0
                
                field_frame = tk.Frame(scrollable_frame, bg='#16213e', padx=10, pady=8)
                field_frame.grid(row=row_num, column=0, columnspan=2, padx=5, pady=5, sticky='ew')
                row_num += 1
                
                self.create_multi_select_field(field_frame, col_name)
            else:
                # 일반 필드 (2열 레이아웃)
                field_frame = tk.Frame(scrollable_frame, bg='#16213e', padx=10, pady=8)
                field_frame.grid(row=row_num, column=col_idx, padx=5, pady=5, sticky='nsew')
                
                option_info = self.get_option_info(col_name)
                label_text = f"🔽 {col_name}" if option_info else col_name
                
                tk.Label(field_frame, text=label_text, font=('맑은 고딕', 9, 'bold'), fg='#e94560', bg='#16213e').pack(anchor='w')
                
                entry = self.create_entry_widget(field_frame, col_name, option_info)
                entry.pack(fill=tk.X, pady=(5, 0))
                self.entries[col_name] = entry
                
                col_idx += 1
                if col_idx >= 2:
                    col_idx = 0
                    row_num += 1
        
        scrollable_frame.grid_columnconfigure(0, weight=1)
        scrollable_frame.grid_columnconfigure(1, weight=1)
    
    def create_radio_field(self, parent, col_name):
        """라디오 버튼 필드 생성 (하나만 선택)"""
        option_info = self.get_option_info(col_name)
        if not option_info:
            return
        
        tk.Label(parent, text=f"🔘 {col_name}", font=('맑은 고딕', 9, 'bold'), fg='#00b894', bg='#16213e').pack(anchor='w')
        
        # 라디오 버튼 프레임
        rb_frame = tk.Frame(parent, bg='#16213e')
        rb_frame.pack(fill=tk.X, pady=(5, 0))
        
        # 라디오 버튼 변수 저장
        if not hasattr(self, 'radio_vars'):
            self.radio_vars = {}
        
        var = tk.StringVar(value="")
        self.radio_vars[col_name] = var
        
        for i, value in enumerate(option_info["values"]):
            display = option_info["display"].get(value, value)
            
            rb = tk.Radiobutton(
                rb_frame,
                text=display,
                variable=var,
                value=value,
                font=('맑은 고딕', 9),
                fg='white',
                bg='#16213e',
                selectcolor='#2a2a4e',
                activebackground='#16213e',
                activeforeground='white'
            )
            rb.grid(row=0, column=i, sticky='w', padx=8, pady=2)
        
        # 마커
        self.entries[col_name] = "RADIO"
    
    def create_multi_select_field(self, parent, col_name):
        """멀티 선택 필드 생성 (연령, 인종)"""
        option_info = self.get_option_info(col_name)
        if not option_info:
            return
        
        tk.Label(parent, text=f"☑️ {col_name} (다중 선택 가능)", font=('맑은 고딕', 9, 'bold'), fg='#fdcb6e', bg='#16213e').pack(anchor='w')
        
        # 체크박스 프레임
        cb_frame = tk.Frame(parent, bg='#16213e')
        cb_frame.pack(fill=tk.X, pady=(5, 0))
        
        # 체크박스 변수들 저장
        if not hasattr(self, 'multi_select_vars'):
            self.multi_select_vars = {}
        self.multi_select_vars[col_name] = {}
        
        for i, value in enumerate(option_info["values"]):
            display = option_info["display"].get(value, value)
            var = tk.BooleanVar(value=False)
            self.multi_select_vars[col_name][value] = var
            
            cb = tk.Checkbutton(
                cb_frame,
                text=display,
                variable=var,
                font=('맑은 고딕', 9),
                fg='white',
                bg='#16213e',
                selectcolor='#2a2a4e',
                activebackground='#16213e',
                activeforeground='white'
            )
            cb.grid(row=i // 5, column=i % 5, sticky='w', padx=5, pady=2)
        
        # 숨겨진 엔트리 (저장용 마커)
        self.entries[col_name] = "MULTI_SELECT"
        
    def create_entry_widget(self, parent, col_name, option_info):
        """입력 위젯 생성"""
        if option_info:
            display_values = [""] + [option_info["display"].get(v, v) for v in option_info["values"]]
            for v in option_info["values"]:
                disp = option_info["display"].get(v, v)
                self.display_to_value[disp] = v
                self.value_to_display[v] = disp
            return ttk.Combobox(parent, values=display_values, width=40)
            
        elif col_name == "퀄리티 점수":
            return ttk.Spinbox(parent, from_=0, to=5, width=38)
            
        elif col_name == "인원 수":
            return ttk.Spinbox(parent, from_=0, to=3, width=38)
            
        elif col_name in ["Collection", "Title", "Title ko"]:
            return tk.Text(parent, height=3, width=40, bg='#2a2a4e', fg='white', insertbackground='white', font=('맑은 고딕', 10))
            
        else:
            return ttk.Entry(parent, width=40)
        
    def create_all_tab(self):
        """전체 보기 탭"""
        tab_frame = ttk.Frame(self.notebook, style='TFrame')
        self.notebook.add(tab_frame, text="📋 전체 보기")
        
        canvas = tk.Canvas(tab_frame, bg='#1a1a2e', highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='TFrame')
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind("<MouseWheel>", on_mousewheel)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        row_idx = 0
        for col_name in self.headers:
            if col_name in self.entries:
                continue
            
            col = row_idx % 2
            row = row_idx // 2
            
            field_frame = tk.Frame(scrollable_frame, bg='#16213e', padx=10, pady=8)
            field_frame.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            
            tk.Label(field_frame, text=col_name, font=('맑은 고딕', 9, 'bold'), fg='#e94560', bg='#16213e').pack(anchor='w')
            
            entry = ttk.Entry(field_frame, width=40)
            entry.pack(fill=tk.X, pady=(5, 0))
            self.entries[col_name] = entry
            row_idx += 1
            
    def create_table_tab(self):
        """테이블 뷰 탭"""
        tab_frame = ttk.Frame(self.notebook, style='TFrame')
        self.notebook.add(tab_frame, text="📊 테이블 뷰")
        
        columns = self.headers
        self.tree = ttk.Treeview(tab_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, minwidth=50)
        
        v_scroll = ttk.Scrollbar(tab_frame, orient="vertical", command=self.tree.yview)
        h_scroll = ttk.Scrollbar(tab_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.tree.grid(row=0, column=0, sticky='nsew', padx=10, pady=10)
        v_scroll.grid(row=0, column=1, sticky='ns', pady=10)
        h_scroll.grid(row=1, column=0, sticky='ew', padx=10)
        
        tab_frame.grid_rowconfigure(0, weight=1)
        tab_frame.grid_columnconfigure(0, weight=1)
        
        self.tree.bind('<Double-1>', self.on_tree_double_click)
        self.refresh_table()
        
    def refresh_table(self):
        """테이블 데이터 갱신"""
        if not hasattr(self, 'tree'):
            return
            
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for i, row in enumerate(self.data):
            values = [row.get(h, '') for h in self.headers]
            tag = 'current' if i == self.current_index else ''
            self.tree.insert('', 'end', values=values, tags=(tag,))
        
        self.tree.tag_configure('current', background='#e94560', foreground='white')
        
    def on_tree_double_click(self, event):
        """트리뷰 더블클릭"""
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            idx = self.tree.index(item)
            self.save_current_row()
            self.current_index = idx
            self.display_current_row()
            self.notebook.select(0)
            
    def create_bottom_buttons(self, parent):
        """하단 버튼"""
        btn_frame = ttk.Frame(parent, style='TFrame')
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(btn_frame, text="💾 현재 행 저장", command=self.save_current_row, style='Save.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="💾 저장 & 다음 ▶", command=self.save_and_next, style='Save.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="📥 파일로 저장 (Ctrl+S)", command=self.save_file, style='Save.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="📝 다른 이름으로 저장", command=self.save_as, style='TButton').pack(side=tk.LEFT, padx=10)
        
    def create_statusbar(self, parent):
        """상태바"""
        self.statusbar = tk.Label(
            parent,
            text="준비됨 | Ctrl+Z(되돌리기), Ctrl+Shift+Z(다시실행), ↑↓(탭), Ctrl+←→(행)",
            font=('맑은 고딕', 9),
            fg='#a0a0a0',
            bg='#16213e',
            pady=8
        )
        self.statusbar.pack(fill=tk.X)
        
    def open_file(self):
        """CSV 파일 열기"""
        file_path = filedialog.askopenfilename(
            title="CSV 파일 선택",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialdir=Path(__file__).parent
        )
        if file_path:
            self.load_csv(file_path)
            
    def load_csv(self, file_path):
        """CSV 파일 로드"""
        try:
            encodings = ['utf-8', 'utf-8-sig', 'cp949', 'euc-kr']
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding, newline='') as f:
                        reader = csv.DictReader(f)
                        self.headers = reader.fieldnames
                        self.data = list(reader)
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise UnicodeDecodeError("지원하는 인코딩을 찾을 수 없습니다.")
            
            self.file_path = file_path
            self.current_index = 0
            self.modified = False
            self.undo_stack.clear()
            self.redo_stack.clear()
            
            self.setup_tabs_for_data()
            self.display_current_row()
            
            self.file_label.config(text=f"📄 {Path(file_path).name} ({len(self.data)}행)")
            self.update_status(f"파일 로드 완료: {file_path}")
            
        except Exception as e:
            messagebox.showerror("오류", f"파일을 열 수 없습니다:\n{str(e)}")
            
    def display_current_row(self):
        """현재 행 데이터 표시"""
        if not self.data:
            return
            
        row = self.data[self.current_index]
        
        for col_name, entry in self.entries.items():
            # MULTI 마커는 건너뜀 (키워드 필드)
            if entry == "MULTI":
                continue
            
            # RADIO 마커 (라디오 버튼 필드)
            if entry == "RADIO":
                self.display_radio(col_name, row.get(col_name, ''))
                continue
            
            # MULTI_SELECT 마커 (연령, 인종)
            if entry == "MULTI_SELECT":
                self.display_multi_select(col_name, row.get(col_name, ''))
                continue
                
            value = row.get(col_name, '')
            
            if isinstance(entry, tk.Text):
                entry.delete('1.0', tk.END)
                entry.insert('1.0', str(value) if value else '')
            elif isinstance(entry, ttk.Combobox):
                display_val = self.value_to_display.get(str(value), str(value) if value else '')
                entry.set(display_val)
            elif isinstance(entry, ttk.Spinbox):
                entry.delete(0, tk.END)
                entry.insert(0, str(value) if value else '0')
            else:
                entry.delete(0, tk.END)
                entry.insert(0, str(value) if value else '')
        
        # 키워드 필드 표시 (개별 칸)
        self.display_keyword_entries(row)
        
        # 테마/서브테마 연동
        self.on_theme1_changed()
        
        if "Subtheme" in self.entries and self.subtheme_combo:
            value = row.get("Subtheme", '')
            display_val = self.value_to_display.get(str(value), str(value) if value else '')
            self.subtheme_combo.set(display_val)
        
        self.position_label.config(text=f"{self.current_index + 1} / {len(self.data)}")
        self.refresh_table()
    
    def display_radio(self, col_name, value):
        """라디오 버튼 필드 표시"""
        if not hasattr(self, 'radio_vars') or col_name not in self.radio_vars:
            return
        # 빈 값은 "none"으로 표시
        if not value or value == "":
            self.radio_vars[col_name].set("none")
        else:
            self.radio_vars[col_name].set(str(value))
    
    def display_multi_select(self, col_name, value):
        """멀티 선택 필드 표시"""
        if not hasattr(self, 'multi_select_vars') or col_name not in self.multi_select_vars:
            return
        
        # 모든 체크박스 해제
        for var in self.multi_select_vars[col_name].values():
            var.set(False)
        
        # 저장된 값들 체크
        if value:
            selected = [v.strip() for v in str(value).split(',') if v.strip()]
            for val in selected:
                if val in self.multi_select_vars[col_name]:
                    self.multi_select_vars[col_name][val].set(True)
    
    def display_keyword_entries(self, row):
        """키워드 개별 칸에 데이터 표시"""
        if not hasattr(self, 'keyword_entries'):
            return
            
        keyword_fields = {
            1: ("Keyword 1", "Keyword 1 ko"),
            2: ("Keyword 2", "Keyword 2 ko"),
            3: ("Keyword 3", "Keyword 3 ko"),
            4: ("Keyword 4 en", "Keyword 4 ko")
        }
        
        for kw_num, (en_field, ko_field) in keyword_fields.items():
            if kw_num not in self.keyword_entries:
                continue
            
            # EN 값 분리
            en_value = row.get(en_field, '')
            en_parts = [p.strip() for p in str(en_value).split(',') if p.strip()] if en_value else []
            
            # KO 값 분리
            ko_value = row.get(ko_field, '')
            ko_parts = [p.strip() for p in str(ko_value).split(',') if p.strip()] if ko_value else []
            
            # 각 칸에 값 설정
            for i, entry in enumerate(self.keyword_entries[kw_num]['en']):
                entry.delete(0, tk.END)
                if i < len(en_parts):
                    entry.insert(0, en_parts[i])
            
            for i, entry in enumerate(self.keyword_entries[kw_num]['ko']):
                entry.delete(0, tk.END)
                if i < len(ko_parts):
                    entry.insert(0, ko_parts[i])
        
    def save_current_row(self):
        """현재 행 저장"""
        if not self.data:
            return
        
        self.save_state_for_undo()
        row = self.data[self.current_index]
        
        for col_name, entry in self.entries.items():
            # MULTI 마커는 건너뜀 (키워드 필드)
            if entry == "MULTI":
                continue
            
            # RADIO 마커 (라디오 버튼 필드)
            if entry == "RADIO":
                row[col_name] = self.get_radio_value(col_name)
                continue
            
            # MULTI_SELECT 마커 (연령, 인종)
            if entry == "MULTI_SELECT":
                row[col_name] = self.get_multi_select_value(col_name)
                continue
                
            if isinstance(entry, tk.Text):
                value = entry.get('1.0', tk.END).strip()
            elif isinstance(entry, ttk.Combobox):
                display_val = entry.get()
                value = self.display_to_value.get(display_val, display_val)
            else:
                value = entry.get()
            row[col_name] = value
        
        # 키워드 필드 저장 (개별 칸 → 쉼표로 연결)
        self.save_keyword_entries(row)
    
    def get_radio_value(self, col_name):
        """라디오 버튼 필드 값 가져오기"""
        if not hasattr(self, 'radio_vars') or col_name not in self.radio_vars:
            return ''
        value = self.radio_vars[col_name].get()
        # "none"은 빈 값으로 저장
        if value == "none":
            return ""
        return value
    
    def get_multi_select_value(self, col_name):
        """멀티 선택 필드 값 가져오기"""
        if not hasattr(self, 'multi_select_vars') or col_name not in self.multi_select_vars:
            return ''
        
        selected = []
        for value, var in self.multi_select_vars[col_name].items():
            if var.get():
                selected.append(value)
        
        return ', '.join(selected)
        
        self.modified = True
        self.update_status("✅ 현재 행이 저장되었습니다.")
        self.refresh_table()
    
    def save_keyword_entries(self, row):
        """키워드 개별 칸 → CSV 필드로 저장"""
        if not hasattr(self, 'keyword_entries'):
            return
            
        keyword_fields = {
            1: ("Keyword 1", "Keyword 1 ko"),
            2: ("Keyword 2", "Keyword 2 ko"),
            3: ("Keyword 3", "Keyword 3 ko"),
            4: ("Keyword 4 en", "Keyword 4 ko")
        }
        
        for kw_num, (en_field, ko_field) in keyword_fields.items():
            if kw_num not in self.keyword_entries:
                continue
            
            # EN 값 수집
            en_values = []
            for entry in self.keyword_entries[kw_num]['en']:
                val = entry.get().strip()
                if val:
                    en_values.append(val)
            row[en_field] = ', '.join(en_values)
            
            # KO 값 수집
            ko_values = []
            for entry in self.keyword_entries[kw_num]['ko']:
                val = entry.get().strip()
                if val:
                    ko_values.append(val)
            row[ko_field] = ', '.join(ko_values)
        
    def save_and_next(self):
        """저장 후 다음 행"""
        self.save_current_row()
        if self.current_index < len(self.data) - 1:
            self.current_index += 1
            self.display_current_row()
        
    def save_file(self):
        """파일로 저장"""
        if not self.file_path or not self.data:
            self.save_as()
            return
            
        self.save_current_row()
        
        try:
            with open(self.file_path, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=self.headers)
                writer.writeheader()
                writer.writerows(self.data)
            
            self.modified = False
            self.update_status(f"✅ 파일 저장 완료: {self.file_path}")
            messagebox.showinfo("저장 완료", f"파일이 저장되었습니다:\n{self.file_path}")
            
        except Exception as e:
            messagebox.showerror("오류", f"저장 중 오류 발생:\n{str(e)}")
            
    def save_as(self):
        """다른 이름으로 저장"""
        if not self.data:
            messagebox.showwarning("경고", "저장할 데이터가 없습니다.")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="다른 이름으로 저장",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialdir=Path(__file__).parent if not self.file_path else Path(self.file_path).parent
        )
        
        if file_path:
            self.file_path = file_path
            self.save_file()
            self.file_label.config(text=f"📄 {Path(file_path).name} ({len(self.data)}행)")
            
    def first_row(self):
        if self.data:
            self.save_current_row()
            self.current_index = 0
            self.display_current_row()
            
    def prev_row(self):
        if self.data and self.current_index > 0:
            self.save_current_row()
            self.current_index -= 1
            self.display_current_row()
            
    def next_row(self):
        if self.data and self.current_index < len(self.data) - 1:
            self.save_current_row()
            self.current_index += 1
            self.display_current_row()
            
    def last_row(self):
        if self.data:
            self.save_current_row()
            self.current_index = len(self.data) - 1
            self.display_current_row()
            
    def jump_to_row(self):
        try:
            idx = int(self.jump_entry.get()) - 1
            if 0 <= idx < len(self.data):
                self.save_current_row()
                self.current_index = idx
                self.display_current_row()
            else:
                messagebox.showwarning("경고", f"1에서 {len(self.data)} 사이의 숫자를 입력하세요.")
        except ValueError:
            messagebox.showwarning("경고", "올바른 숫자를 입력하세요.")
            
    def update_status(self, message):
        self.statusbar.config(text=message)


def main():
    root = tk.Tk()
    app = LabelingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
