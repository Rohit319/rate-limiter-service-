
import time
from threading import Lock
from flask import Flask, request, jsonify

# ------------------------------
# RateLimiter Class - Token Bucket
# ------------------------------
class RateLimiter:
    def __init__(self, capacity, refill_rate):
        self.capacity = capacity
        self.tokens = capacity
        self.refill_rate = refill_rate
        self.last_refill = time.time()
        self.lock = Lock()

    def allow_request(self):
        with self.lock:
            now = time.time()
            elapsed = now - self.last_refill
            refill_tokens = elapsed * self.refill_rate

            if refill_tokens > 0:
                self.tokens = min(self.capacity, self.tokens + refill_tokens)
                self.last_refill = now

            if self.tokens >= 1:
                self.tokens -= 1
                return True
            return False

# ------------------------------
# Flask App Setup
# ------------------------------
app = Flask(__name__)

user_limiters = {}  # Stores limiter per user

def get_limiter(user_id):
    if user_id not in user_limiters:
        user_limiters[user_id] = RateLimiter(capacity=5, refill_rate=0)
                                            
    return user_limiters[user_id]

@app.route('/')
def home():
    return "Rate Limiter API is running!"

@app.route('/api', methods=['GET'])
def my_api():
    user_id = request.args.get('user_id', 'default')
    limiter = get_limiter(user_id)

    if limiter.allow_request():
        return jsonify({"status": "success", "message": f"Request allowed for user {user_id}"})
    else:
        return jsonify({"status": "error", "message": f"Rate limit exceeded for user {user_id}"}), 429

if __name__ == "__main__":
    app.run(debug=True)
