"""
STANDALONE AI JOB AGENT SERVER
No virtual environment required
Just run: python agent_server.py
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import uuid
from datetime import datetime

class AIJobAgentHandler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = {
                "status": "healthy",
                "service": "AI Job Agent",
                "timestamp": datetime.now().isoformat()
            }
            self.wfile.write(json.dumps(response).encode())
        
        elif self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = {
                "service": "AI Job Agent",
                "version": "1.0.0",
                "endpoints": ["POST /chat", "GET /health"]
            }
            self.wfile.write(json.dumps(response).encode())
        
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        if self.path == '/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode())
                message = data.get('message', '').lower()
                session_id = data.get('session_id', str(uuid.uuid4()))
                
                # Generate response
                response_text = self.generate_response(message)
                
                response = {
                    "reply": response_text,
                    "session_id": session_id,
                    "timestamp": datetime.now().isoformat()
                }
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
                
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                print(f"Error: {e}")
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def generate_response(self, message: str) -> str:
        """Generate AI response based on message"""
        
        if 'hello' in message or 'hi' in message:
            return "👋 Hello! I'm your AI Job Agent. I can help with jobs, skills, resumes, and career guidance."
        
        elif 'job' in message:
            if 'fresher' in message:
                return "Fresher jobs available! Focus on:\n1. Build strong projects\n2. Learn Python/JavaScript\n3. Create GitHub portfolio\n4. Apply for internships"
            else:
                return "Job search tips:\n1. Update LinkedIn profile\n2. Tailor resume for each role\n3. Network strategically\n4. Prepare for interviews"
        
        elif 'resume' in message:
            return "Resume help:\n1. Use action verbs (Developed, Implemented)\n2. Quantify achievements (Increased X by Y%)\n3. Keep it 1-2 pages\n4. ATS-friendly format\n5. Customize for each job"
        
        elif 'interview' in message:
            return "Interview preparation:\n1. Research the company\n2. Practice STAR method\n3. Technical questions practice\n4. Prepare questions to ask\n5. Mock interviews"
        
        elif 'python' in message:
            return "Python roadmap:\n1. Basics (3 weeks)\n2. Data structures (2 weeks)\n3. Projects (1 month)\n4. Specialize: Web(Django/Flask), Data(Pandas/ML), Automation"
        
        elif 'php' in message:
            return "PHP opportunities:\n• Web development roles\n• WordPress/Laravel projects\n• E-commerce development\n• Backend API development"
        
        elif 'ai' in message or 'ml' in message:
            return "AI/ML career path:\n1. Python + Mathematics\n2. Machine Learning algorithms\n3. Deep Learning frameworks\n4. Real-world projects\n5. Portfolio & GitHub"
        
        elif 'thank' in message:
            return "You're welcome! Is there anything else I can help you with?"
        
        elif 'bye' in message:
            return "Goodbye! Best of luck with your career journey! 🚀"
        
        else:
            return "I can help with:\n• Job search strategies\n• Skill learning roadmaps\n• Resume improvement\n• Interview preparation\n• Career guidance\n\nWhat would you like help with?"

def run_server():
    server_address = ('127.0.0.1', 8000)
    httpd = HTTPServer(server_address, AIJobAgentHandler)
    print("=" * 50)
    print("🚀 AI JOB AGENT SERVER STARTED")
    print("📡 Running on: http://127.0.0.1:8000")
    print("💬 Chat endpoint: POST /chat")
    print("❤️  Health check: GET /health")
    print("=" * 50)
    print("Press CTRL+C to stop the server")
    print("=" * 50)
    httpd.serve_forever()

if __name__ == '__main__':
    run_server()