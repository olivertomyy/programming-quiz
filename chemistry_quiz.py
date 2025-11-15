import streamlit as st
import random
import json
import os
import warnings
import logging

# Suppress warnings
warnings.filterwarnings("ignore")
logging.getLogger("streamlit").setLevel(logging.ERROR)

def load_questions_from_json(filename="chemistry_questions.json"):
    """Load questions from JSON file with flexible key handling"""
    try:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                # Try different possible keys
                possible_keys = [
                    "chemistry_questions",
                    "programming_languages_questions", 
                    "questions",
                    "quiz_questions",
                    "test_questions"
                ]
                
                questions = []
                for key in possible_keys:
                    if key in data and isinstance(data[key], list):
                        questions = data[key]
                        st.success(f"✅ Loaded {len(questions)} questions using key: '{key}'")
                        break
                
                if not questions:
                    # If no standard key found, look for any list in the JSON
                    for key, value in data.items():
                        if isinstance(value, list) and len(value) > 0 and isinstance(value[0], dict):
                            if all(k in value[0] for k in ['question', 'options', 'correct_answer']):
                                questions = value
                                st.success(f"✅ Loaded {len(questions)} questions using key: '{key}'")
                                break
                
                if questions:
                    return questions
                else:
                    st.warning(f"⚠️ No valid questions found in {filename}. Creating sample file.")
                    return create_sample_questions_file(filename)
                    
        else:
            st.warning(f"📁 File {filename} not found. Creating sample questions file.")
            return create_sample_questions_file(filename)
            
    except Exception as e:
        st.error(f"❌ Error loading questions: {e}")
        return get_fallback_questions()

def create_sample_questions_file(filename="chemistry_questions.json"):
    """Create a sample questions file if it doesn't exist"""
    sample_questions = {
        "chemistry_questions": [
            {
                "id": 1,
                "topic": "Atomic Structure",
                "question": "The shape of a p orbital is:",
                "options": {
                    "A": "Spherical",
                    "B": "Dumb-bell", 
                    "C": "Double dumb-bell",
                    "D": "Complex"
                },
                "correct_answer": "B"
            },
            {
                "id": 2, 
                "topic": "pH and Acid-Base Chemistry",
                "question": "What is the pH of a 0.001 M HCl solution?",
                "options": {
                    "A": "1",
                    "B": "2",
                    "C": "3",
                    "D": "4"
                },
                "correct_answer": "C"
            }
        ]
    }
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(sample_questions, f, indent=2, ensure_ascii=False)
        st.info(f"📝 Created sample questions file: {filename}")
        return sample_questions["chemistry_questions"]
    except Exception as e:
        st.error(f"❌ Error creating sample file: {e}")
        return []

def get_fallback_questions():
    """Provide fallback questions if JSON loading fails"""
    st.warning("Using fallback questions. Please check your JSON file.")
    return [
        {
            'id': 1,
            'topic': 'General Knowledge',
            'question': 'What is the capital of France?',
            'options': {'A': 'London', 'B': 'Berlin', 'C': 'Paris', 'D': 'Madrid'},
            'correct_answer': 'C'
        }
    ]

def analyze_topics(questions):
    """Analyze and categorize questions by topic"""
    topics = {}
    for q in questions:
        topic = q.get('topic', 'General Knowledge')
        topics[topic] = topics.get(topic, 0) + 1
    return topics

def initialize_quiz_state():
    """Initialize or reset the quiz state"""
    questions = load_questions_from_json()
    
    # If no questions loaded, create sample file and try again
    if not questions:
        questions = create_sample_questions_file()
        if not questions:
            questions = get_fallback_questions()
    
    st.session_state.questions = questions
    st.session_state.current_question = 0
    st.session_state.score = 0
    st.session_state.answered = False
    st.session_state.user_answers = [None] * len(questions)
    st.session_state.quiz_completed = False
    st.session_state.topics = analyze_topics(questions)
    random.shuffle(st.session_state.questions)

def main():
    # Set page configuration
    st.set_page_config(
        page_title="Universal Quiz App",
        page_icon="❓",
        layout="wide"
    )

    # Initialize session state
    if 'questions' not in st.session_state or not st.session_state.questions:
        initialize_quiz_state()
    
    # Header
    st.title("🎯 Universal Quiz App")
    
    # Show warning if no questions
    if not st.session_state.questions:
        st.error("❌ No questions available. Please check your JSON file.")
        if st.button("🔄 Try to Reload Questions"):
            initialize_quiz_state()
            st.rerun()
        return
    
    st.markdown(f"**📚 Questions loaded:** {len(st.session_state.questions)}")
    
    # File management section
    with st.expander("📁 JSON File Management"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Current JSON Status")
            if os.path.exists("chemistry_questions.json"):
                file_size = os.path.getsize("chemistry_questions.json")
                st.success(f"✅ File exists ({file_size} bytes)")
                
                # Show current questions count and detected key
                try:
                    with open("chemistry_questions.json", "r", encoding="utf-8") as f:
                        current_data = json.load(f)
                        # Find the key being used
                        detected_key = None
                        for key in ["chemistry_questions", "programming_languages_questions", "questions"]:
                            if key in current_data:
                                detected_key = key
                                break
                        
                        if detected_key:
                            current_count = len(current_data.get(detected_key, []))
                            st.write(f"Questions in file: {current_count}")
                            st.write(f"Detected key: '{detected_key}'")
                        else:
                            st.write("No standard key detected")
                except Exception as e:
                    st.write(f"Error reading file: {e}")
                
                st.download_button(
                    label="📥 Download Current JSON",
                    data=json.dumps({"questions": st.session_state.questions}, indent=2),
                    file_name="quiz_questions.json",
                    mime="application/json"
                )
            else:
                st.error("❌ JSON file not found")
        
        with col2:
            st.subheader("Upload New Questions")
            uploaded_file = st.file_uploader("Choose a JSON file", type="json")
            if uploaded_file is not None:
                try:
                    new_data = json.load(uploaded_file)
                    
                    # Find questions in uploaded file
                    new_questions = []
                    possible_keys = [
                        "chemistry_questions",
                        "programming_languages_questions",
                        "questions", 
                        "quiz_questions",
                        "test_questions"
                    ]
                    
                    for key in possible_keys:
                        if key in new_data and isinstance(new_data[key], list):
                            new_questions = new_data[key]
                            st.info(f"Detected key: '{key}' with {len(new_questions)} questions")
                            break
                    
                    if not new_questions:
                        # Try to find any list with question structure
                        for key, value in new_data.items():
                            if isinstance(value, list) and len(value) > 0:
                                if all(k in value[0] for k in ['question', 'options', 'correct_answer']):
                                    new_questions = value
                                    st.info(f"Detected key: '{key}' with {len(new_questions)} questions")
                                    break
                    
                    if new_questions:
                        if st.button(f"🔄 Load {len(new_questions)} questions from uploaded file"):
                            st.session_state.questions = new_questions
                            st.session_state.current_question = 0
                            st.session_state.score = 0
                            st.session_state.answered = False
                            st.session_state.user_answers = [None] * len(new_questions)
                            st.session_state.quiz_completed = False
                            st.session_state.topics = analyze_topics(new_questions)
                            random.shuffle(st.session_state.questions)
                            st.success(f"✅ Loaded {len(new_questions)} questions!")
                            st.rerun()
                    else:
                        st.warning("No valid questions found in uploaded file")
                except Exception as e:
                    st.error(f"❌ Error reading uploaded file: {e}")

        st.subheader("💡 JSON Format Help")
        st.write("""
        Your JSON file should have one of these structures:
        
        **Option 1:**
        ```json
        {
          "chemistry_questions": [...]
        }
        ```
        
        **Option 2:**
        ```json
        {
          "programming_languages_questions": [...]
        }
        ```
        
        **Option 3:**
        ```json
        {
          "questions": [...]
        }
        ```
        """)
    
    # Sidebar for progress
    with st.sidebar:
        st.header("📊 Quiz Progress")
        
        if st.session_state.questions:
            current_score = st.session_state.score
            total_questions = len(st.session_state.questions)
            
            if not st.session_state.quiz_completed:
                total_attempted = st.session_state.current_question + 1
                progress = total_attempted / total_questions
            else:
                total_attempted = total_questions
                progress = 1.0
            
            st.write(f"**Score:** {current_score}/{total_attempted}")
            st.progress(progress)
            st.write(f"**Question:** {total_attempted} of {total_questions}")
        
        if st.button("🔄 Restart Quiz", use_container_width=True):
            initialize_quiz_state()
            st.rerun()
        
        if st.button("🔄 Reload from JSON", use_container_width=True):
            initialize_quiz_state()
            st.rerun()
        
        if st.session_state.questions:
            st.header("📚 Topics Covered")
            for topic, count in st.session_state.topics.items():
                st.write(f"• {topic}: {count} questions")
        
        st.header("💡 How to Add Questions")
        st.write("1. Edit your JSON file")
        st.write("2. Use any of the supported key names")
        st.write("3. Click 'Reload from JSON'")
        st.write("4. Or upload a new JSON file")
    
    # Main quiz interface (same as before)
    if not st.session_state.quiz_completed:
        # Display current question
        current_q = st.session_state.questions[st.session_state.current_question]
        
        st.subheader(f"❓ Question {st.session_state.current_question + 1}")
        if 'topic' in current_q:
            st.caption(f"**Topic:** {current_q['topic']}")
        st.markdown(f"**{current_q['question']}**")
        
        # Display options
        option_labels = list(current_q['options'].keys())
        
        if not st.session_state.answered:
            user_answer = st.radio(
                "Select your answer:",
                option_labels,
                format_func=lambda x: f"{x}. {current_q['options'][x]}",
                key=f"q{st.session_state.current_question}"
            )
        else:
            # Show color-coded options after answer
            st.write("### Answer Review:")
            for option in option_labels:
                option_text = f"{option}. {current_q['options'][option]}"
                if option == current_q['correct_answer']:
                    st.success(f"✅ {option_text} **- Correct Answer**")
                elif option == st.session_state.user_answers[st.session_state.current_question]:
                    st.error(f"❌ {option_text} **- Your Answer**")
                else:
                    st.info(f"📝 {option_text}")
        
        # Navigation buttons
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.session_state.current_question > 0:
                if st.button("← Previous Question", use_container_width=True):
                    st.session_state.current_question -= 1
                    st.session_state.answered = False
                    st.rerun()
        
        with col2:
            if not st.session_state.answered:
                if st.button("🚀 Submit Answer", type="primary", use_container_width=True):
                    st.session_state.answered = True
                    st.session_state.user_answers[st.session_state.current_question] = user_answer
                    
                    if user_answer == current_q['correct_answer']:
                        st.session_state.score += 1
                        st.balloons()
                        st.success("### ✅ Correct! Excellent work!")
                    else:
                        st.error(f"### ❌ Incorrect! The correct answer is {current_q['correct_answer']}")
                    
                    st.rerun()
        
        with col3:
            if st.session_state.answered:
                if st.button("Next Question →", use_container_width=True):
                    st.session_state.current_question += 1
                    st.session_state.answered = False
                    if st.session_state.current_question >= len(st.session_state.questions):
                        st.session_state.quiz_completed = True
                    st.rerun()
    
    else:
        # Quiz completed (same as before)
        st.balloons()
        st.success("## 🎉 Quiz Completed! Amazing job!")
        
        score_percentage = (st.session_state.score / len(st.session_state.questions)) * 100
        
        st.subheader("📈 Final Results")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Questions", len(st.session_state.questions))
        with col2:
            st.metric("Correct Answers", st.session_state.score)
        with col3:
            st.metric("Final Score", f"{score_percentage:.1f}%")
        
        # Performance message
        if score_percentage >= 90:
            st.success("### 🏆 Outstanding! Quiz Master!")
        elif score_percentage >= 80:
            st.success("### 🌟 Excellent! Strong Understanding!")
        elif score_percentage >= 70:
            st.info("### 👍 Very Good! Solid Knowledge!")
        elif score_percentage >= 60:
            st.warning("### 📚 Good! Keep Practicing!")
        else:
            st.error("### 💪 Don't Stop! Review and Try Again!")
        
        # Topic-wise performance
        st.subheader("📊 Topic-wise Performance")
        topic_performance = {}
        for i, question in enumerate(st.session_state.questions):
            topic = question.get('topic', 'General Knowledge')
            if topic not in topic_performance:
                topic_performance[topic] = {'correct': 0, 'total': 0}
            topic_performance[topic]['total'] += 1
            if st.session_state.user_answers[i] == question['correct_answer']:
                topic_performance[topic]['correct'] += 1
        
        for topic, perf in topic_performance.items():
            percentage = (perf['correct'] / perf['total']) * 100
            st.write(f"**{topic}:** {perf['correct']}/{perf['total']} ({percentage:.1f}%)")
        
        # Review answers
        st.subheader("🔍 Review Your Answers")
        for i, question in enumerate(st.session_state.questions):
            with st.expander(f"Question {i+1}: {question['question']}"):
                if 'topic' in question:
                    st.write(f"**Topic:** {question['topic']}")
                
                user_ans = st.session_state.user_answers[i]
                correct_ans = question['correct_answer']
                
                st.write(f"**Your answer:** {user_ans}. {question['options'][user_ans] if user_ans else 'Not answered'}")
                st.write(f"**Correct answer:** {correct_ans}. {question['options'][correct_ans]}")
                
                if user_ans == correct_ans:
                    st.success("✅ You answered this correctly!")
                else:
                    st.error("❌ You answered this incorrectly.")

if __name__ == "__main__":
    main()