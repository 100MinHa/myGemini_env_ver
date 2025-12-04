import os
import sys
from dotenv import load_dotenv
# MySQL 라이브러리 추가
import pymysql
from datetime import datetime

# Google GenAI SDK
from google import genai 
# 'google.generativeai.errors'는 genai 내부에 포함되어 있습니다.


# PySide6 라이브러리 임포트
from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
                            QMetaObject, QObject, QPoint, QRect,
                            QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
                            QFont, QFontDatabase, QGradient, QIcon,
                            QImage, QKeySequence, QLinearGradient, QPainter,
                            QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QLineEdit,
                            QMainWindow, QPushButton, QScrollArea, QSizePolicy,
                            QSpacerItem, QVBoxLayout, QWidget, QMessageBox)


# ----------------------------------------------------
# 1. Qt Designer에서 변환된 UI 클래스 (Ui_MainWindow)
# ----------------------------------------------------
class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(600, 500)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.centralwidget.setStyleSheet(u"background-color: #f0f0f0;")
        
        self.verticalLayout = QVBoxLayout(self.centralwidget)
        self.verticalLayout.setSpacing(10)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(15, 15, 15, 15)
        
        self.scrollArea = QScrollArea(self.centralwidget)
        self.scrollArea.setObjectName(u"scrollArea")
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.setStyleSheet(u"QScrollArea { border: 1px solid #d0d0d0; border-radius: 8px; background-color: white; }")
        
        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName(u"scrollAreaWidgetContents")
        
        self.verticalLayout_2 = QVBoxLayout(self.scrollAreaWidgetContents)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(15, 15, 15, 15)
        
        self.lblAnswer = QLabel(self.scrollAreaWidgetContents)
        self.lblAnswer.setObjectName(u"lblAnswer")
        self.lblAnswer.setTextFormat(Qt.RichText)
        self.lblAnswer.setAlignment(Qt.AlignLeading | Qt.AlignLeft | Qt.AlignTop)
        self.lblAnswer.setWordWrap(True)
        self.lblAnswer.setStyleSheet(u"font-size: 14px; color: #333; padding: 0;") 

        self.verticalLayout_2.addWidget(self.lblAnswer)

        self.verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        self.verticalLayout_2.addItem(self.verticalSpacer)

        self.scrollArea.setWidget(self.scrollAreaWidgetContents)
        self.verticalLayout.addWidget(self.scrollArea)

        # Input and Send Button Layout
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setSpacing(10)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        
        self.lineEditMyQuestion = QLineEdit(self.centralwidget)
        self.lineEditMyQuestion.setObjectName(u"lineEditMyQuestion")
        self.lineEditMyQuestion.setMinimumSize(QSize(0, 45))
        self.lineEditMyQuestion.setStyleSheet(u"padding: 10px; border: 1px solid #aaa; border-radius: 22px; background-color: white;")

        self.horizontalLayout.addWidget(self.lineEditMyQuestion)

        self.btnSend = QPushButton(self.centralwidget)
        self.btnSend.setObjectName(u"btnSend")
        self.btnSend.setMinimumSize(QSize(80, 45))
        self.btnSend.setToolTip(QCoreApplication.translate("MainWindow", u"질문 전송", None))
        self.btnSend.setStyleSheet(u"QPushButton {background-color: #1a73e8; color: white; border-radius: 22px; font-weight: bold; font-size: 14px;} QPushButton:hover {background-color: #185abc;} QPushButton:disabled {background-color: #999999;}")
        self.btnSend.setText(QCoreApplication.translate("MainWindow", u"전송", None))

        self.horizontalLayout.addWidget(self.btnSend)
        self.verticalLayout.addLayout(self.horizontalLayout)

        MainWindow.setCentralWidget(self.centralwidget)
        self.retranslateUi(MainWindow)
        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Gemini Chat (Qt6/PySide6)", None))
        self.lineEditMyQuestion.setPlaceholderText(QCoreApplication.translate("MainWindow", u"여기에 질문을 입력하세요...", None))
        # retranslateUi


# ----------------------------------------------------
# 2. 메인 애플리케이션 로직 (UI 클래스 상속)
# ----------------------------------------------------
class GeminiChatApp(QMainWindow, Ui_MainWindow):
    
    # 🚨 DB 연결 정보 (당신의 환경에 맞게 수정 필요)
    DB_HOST = 'bitnmeta2.synology.me'
    DB_USER = 'iyrc'
    DB_PASSWD = 'Dodan1004!'
    DB_NAME = 'gemini_ai'
    DB_PORT = 3307
    DB_TABLE = 'chat_history' # ★ 실제 테이블 이름 확인

    def __init__(self):
        super().__init__()
        
        self.setupUi(self)
        self.setWindowTitle("Gemini Chat (PySide6 - DB Integrated)")
        
        # UI 업데이트 시, 로딩 메시지를 대체하기 위해 사용되는 임시 변수
        self.display_history = ""
        self.loading_message_html = "" # 로딩 메시지 HTML을 저장할 변수 추가
        self.initial_message = "새로운 Gemini 챗 세션입니다. 궁금한 점을 편하게 질문해 주세요."

        # API 키 로드 및 클라이언트 설정
        try:
            load_dotenv()
            API_KEY = os.getenv("GEMINI_API_KEY")
            
            if not API_KEY:
                raise ValueError("GEMINI_API_KEY 환경 변수가 설정되지 않았습니다.")
            
            self.client = genai.Client(api_key=API_KEY)
            self.api_key_set = True

        except Exception as e:
            error_msg = f"API 클라이언트 초기화 오류: {e}"
            QMessageBox.critical(self, "API 오류", error_msg)
            self.lblAnswer.setText(f"❌ {error_msg}")
            self.btnSend.setEnabled(False)
            self.api_key_set = False
            return
        
        # 초기 메시지 설정
        self.display_history = self._format_gemini_response(self.initial_message, is_initial=True)
        self.lblAnswer.setText(self.display_history)

        # 이벤트 연결
        self.btnSend.clicked.connect(self.send_question)
        self.lineEditMyQuestion.returnPressed.connect(self.send_question)
        
    def _format_user_message(self, text):
        """사용자 메시지를 HTML로 포맷합니다. (타임스탬프 추가)"""
        current_time_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        safe_text = text.replace('<', '&lt;').replace('>', '&gt;')
        return f"""
        <div style="background-color: #e3f2fd; padding: 12px; border-radius: 8px; margin-bottom: 15px; border-left: 5px solid #2196F3; color: #1565C0;">
            <strong>🙋‍♂️ 나</strong> <span style="font-size: 10px; color: #666;">({current_time_str})</span>:
            <p style="margin-top: 5px; margin-bottom: 0;">{safe_text}</p>
        </div>
        """

    # 🚨 수정된 부분: is_loading 플래그 추가 및 로딩 메시지 포맷 단순화
    def _format_gemini_response(self, text, is_initial=False, is_db_answer=False, is_loading=False):
        """Gemini 응답을 HTML로 포맷합니다. (타임스탬프 및 DB 표시 추가)"""
        formatted_text = text.replace('\n', '<br>') 
        
        # 로딩 메시지 포맷 (가장 단순화)
        if is_loading:
            return f"""
            <div style="background-color: #fff3e0; padding: 12px; border-radius: 8px; margin-bottom: 15px; border-left: 5px solid #FF9800; color: #E65100;">
                <p style="margin-top: 0; margin-bottom: 0;">{text}</p>
            </div>
            """

        current_time_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # DB 답변인 경우, 출처를 명시
        source_tag = "<br><em style='font-size: 12px; color: #4CAF50;'>[DB 기록 기반 답변]</em>" if is_db_answer else ""
        
        header_content = f"<strong>✨ Gemini</strong> <span style='font-size: 10px; color: #666;'>({current_time_str})</span>:"
        
        if is_initial:
            return f"""
            <div style="background-color: #f9f9f9; padding: 12px; border-radius: 8px; margin-bottom: 15px; border-left: 5px solid #4CAF50; color: #333;">
                {header_content}
                <p style="margin-top: 5px; margin-bottom: 0;">{formatted_text}{source_tag}</p>
            </div>
            """
        
        return f"""
        <div style="background-color: #f3e5f5; padding: 12px; border-radius: 8px; margin-bottom: 15px; border-left: 5px solid #9C27B0; color: #6A1B9A;">
            {header_content}
            <p style="margin-top: 5px; margin-bottom: 0;">{formatted_text}{source_tag}</p>
        </div>
        """

    # ----------------------------------------------------
    # ★ DB 기능 1: MySQL에서 답변 검색 
    # ----------------------------------------------------
    def get_answer_from_mysql(self, question):
        conn = None
        try:
            conn = pymysql.connect(
                host=self.DB_HOST,
                user=self.DB_USER,
                passwd=self.DB_PASSWD,
                db=self.DB_NAME,
                charset='utf8',
                port=self.DB_PORT,
                cursorclass=pymysql.cursors.DictCursor
            )
            with conn.cursor() as cursor:
                # 완벽하게 일치하는 질문을 찾습니다.
                sql = f"SELECT answer FROM {self.DB_TABLE} WHERE question = %s ORDER BY created_at DESC LIMIT 1"
                cursor.execute(sql, (question,))
                result = cursor.fetchone()
                
                if result:
                    print(f"✅ DB 검색 성공: 질문 일치")
                    return result['answer']
                return None

        except Exception as e:
            print(f"❌ MySQL 검색 실패: {e}")
            return None
        
        finally:
            if conn:
                conn.close()

    # ----------------------------------------------------
    # ★ DB 기능 2: MySQL에 질문-응답 저장 
    # ----------------------------------------------------
    def save_to_mysql(self, question, answer):
        conn = None
        try:
            current_time_db = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            conn = pymysql.connect(
                host=self.DB_HOST,
                user=self.DB_USER,
                passwd=self.DB_PASSWD,
                db=self.DB_NAME,
                charset='utf8',
                port=self.DB_PORT,
                cursorclass=pymysql.cursors.DictCursor
            )

            with conn.cursor() as cursor:
                sql = f"INSERT INTO {self.DB_TABLE} (question, answer, created_at) VALUES (%s, %s, %s)"
                cursor.execute(sql, (question, answer, current_time_db))
            
            conn.commit()
            print(f"✅ MySQL 저장 성공: {current_time_db}")

        except Exception as e:
            print(f"❌ MySQL 저장 실패: {e}")
        
        finally:
            if conn:
                conn.close()

    # ----------------------------------------------------
    # ★ 수정된 메인 로직: UI 업데이트 로직 개선
    # ----------------------------------------------------
    def send_question(self):
        if not hasattr(self, 'client') or not self.api_key_set:
            self.lblAnswer.setText("API 키 설정이 올바르지 않아 질문을 보낼 수 없습니다. 키를 확인하세요.")
            return

        user_question = self.lineEditMyQuestion.text().strip()
        if not user_question:
            return

        # 1. 사용자 질문을 기록하고 UI에 즉시 표시
        self.display_history += self._format_user_message(user_question)
        
        # 2. 로딩 메시지를 생성하고 self.loading_message_html에 저장
        loading_text = "... 데이터베이스와 Gemini가 응답을 준비 중입니다 ..."
        self.loading_message_html = self._format_gemini_response(loading_text, is_loading=True)
        
        # 로딩 메시지를 포함하여 UI에 표시
        self.lblAnswer.setText(self.display_history + self.loading_message_html) 
        
        self.btnSend.setEnabled(False) 
        self.lineEditMyQuestion.setEnabled(False)
        QApplication.processEvents()

        try:
            final_answer = ""
            is_db_answer = False
            
            # 1. DB에서 답변 검색
            db_answer = self.get_answer_from_mysql(user_question)

            if db_answer:
                # 2. DB에 답변이 있을 경우, DB 답변 사용
                final_answer = db_answer
                is_db_answer = True
            else:
                # 3. DB에 답변이 없을 경우, Gemini API 호출
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=user_question
                )
                final_answer = response.text
                is_db_answer = False
                
                # 4. API로 얻은 답변을 DB에 저장 
                self.save_to_mysql(user_question, final_answer)

            # 5. UI 최종 업데이트: 로딩 메시지를 제거하고 최종 답변 추가 (가장 안정적인 방식)
            
            # 최종 답변 HTML 생성
            final_answer_html = self._format_gemini_response(final_answer, is_db_answer=is_db_answer)
            
            # 현재 전체 텍스트를 가져와서 로딩 메시지를 최종 답변으로 대체
            current_full_text = self.lblAnswer.text()
            current_full_text = current_full_text.replace(self.loading_message_html, final_answer_html)
            
            # display_history에는 최종 답변을 기록
            self.display_history += final_answer_html
            
            self.lblAnswer.setText(current_full_text) # 최종 결과 표시

        except genai.errors.APIError as api_e: 
            error_message = f"Gemini API 호출 오류: {api_e}"
            QMessageBox.critical(self, "API 호출 오류", error_message)
            self._handle_error_ui(error_message)
            
        except Exception as e:
            error_message = f"처리 중 일반 오류 발생: {e}"
            QMessageBox.critical(self, "처리 오류", error_message)
            self._handle_error_ui(error_message)
            
        finally:
            self.lineEditMyQuestion.clear()
            self.btnSend.setEnabled(True)
            self.lineEditMyQuestion.setEnabled(True)
            QApplication.processEvents()
            self.scrollArea.verticalScrollBar().setValue(self.scrollArea.verticalScrollBar().maximum())

    # 🚨 수정된 부분: _handle_error_ui 함수도 새로운 로딩 메시지 변수 사용
    def _handle_error_ui(self, error_message):
        """오류 발생 시 UI를 복구하고 오류 메시지를 표시합니다."""
        error_html = self._format_gemini_response(f"❌ 오류: {error_message}", is_loading=True)
        
        # 로딩 메시지를 오류 메시지로 대체
        current_full_text = self.lblAnswer.text()
        if self.loading_message_html and self.loading_message_html in current_full_text:
             current_full_text = current_full_text.replace(self.loading_message_html, error_html)
        else:
             current_full_text += error_html
             
        self.lblAnswer.setText(current_full_text)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GeminiChatApp()
    window.show()
    sys.exit(app.exec())