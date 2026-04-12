from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session,
    url_for,
    jsonify,
    flash,
)
import sqlite3
import random
import requests
import os
import subprocess
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "supersecretkey123"


# ------------------ DB INITIALIZATION ------------------
def init_db():
    con = sqlite3.connect("database.db")
    cur = con.cursor()

    cur.execute(
        "CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT, password TEXT)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS favorites(id INTEGER PRIMARY KEY, user_id INTEGER, question TEXT)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, user_id INTEGER, note TEXT)"
    )

    con.commit()
    con.close()


init_db()

# ------------------ ROUTES ------------------


app = Flask(__name__)
app.secret_key = "permanent_storage_key"

# Database Setup
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["UPLOAD_FOLDER"] = "static/uploads"
db = SQLAlchemy(app)


# User Table Model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), default="User_123")
    email = db.Column(db.String(100), default="user@example.com")
    phone = db.Column(db.String(20), default="9876543210")
    age = db.Column(db.String(10), default="25")
    location = db.Column(db.String(100), default="Chennai")
    password = db.Column(db.String(100), default="password123")
    profile_pic = db.Column(db.String(100), default="default.png")
    notifications = db.Column(db.Boolean, default=True)


# Create Database File
with app.app_context():
    db.create_all()
    if not User.query.first():
        db.session.add(User())
        db.session.commit()


@app.route("/profile")
def profile():
    user = User.query.first()
    return render_template("profile.html", user=user)


@app.route("/update_profile", methods=["POST"])
def update_profile():
    user = User.query.first()

    # Details irundha mattum update pannu, illana pazhaya details-aiye vai
    new_name = request.form.get("username")
    if new_name:
        user.username = new_name
        user.email = request.form.get("email")
        user.phone = request.form.get("phone")
        user.location = request.form.get("location")
        user.notifications = "notifications" in request.form

    if "profile_pic" in request.files:
        file = request.files["profile_pic"]
        if file.filename != "":
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], "profile.png"))
            user.profile_pic = "profile.png"

    db.session.commit()
    flash("Successfully Updated!")
    return redirect(url_for("profile"))


@app.route("/")
def home():
    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        con = sqlite3.connect("database.db")
        cur = con.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?", (username, password)
        )
        user = cur.fetchone()
        con.close()

        if user:
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid login details")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        con = sqlite3.connect("database.db")
        cur = con.cursor()
        cur.execute(
            "INSERT INTO users(username, password) VALUES(?,?)", (username, password)
        )
        con.commit()
        con.close()

        return redirect("/login")

    return render_template("register.html")


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("dashboard.html")


@app.route("/company_questions")
def company_questions():
    companies = {
        "Google": [
            {
                "id": 1,
                "text": "Explain the PageRank algorithm.",
                "keywords": ["webgraph", "links", "ranking"],
                "answer": "PageRank works by counting the number and quality of links to a page to determine a rough estimate of how important the website is.",
            },
            {
                "id": 2,
                "text": "How do you handle datasets larger than memory?",
                "keywords": ["external sort", "sharding", "mapreduce"],
                "answer": "Use external merge sort, distributed file systems like GFS, or process data in parallel chunks using MapReduce.",
            },
            {
                "id": 3,
                "text": "What is the difference between GFS and HDFS?",
                "keywords": ["master", "namenode", "replication"],
                "answer": "GFS uses a single Master; HDFS uses a NameNode. GFS is optimized for massive concurrent appends common at Google.",
            },
            {
                "id": 4,
                "text": "Design a URL shortener.",
                "keywords": ["base62", "hashing", "nosql"],
                "answer": "Use a distributed ID generator, convert IDs to Base62, and store mappings in a fast NoSQL database like Bigtable.",
            },
            {
                "id": 5,
                "text": "Explain MapReduce.",
                "keywords": ["mapping", "shuffling", "reducing"],
                "answer": "It processes large data sets with a parallel, distributed algorithm on a cluster by mapping data to keys and reducing values.",
            },
            {
                "id": 6,
                "text": "How does Bigtable handle sparse data?",
                "keywords": ["rows", "columns", "timestamps"],
                "answer": "It is a sparse, distributed, persistent multi-dimensional sorted map indexed by row, column, and timestamp.",
            },
            {
                "id": 7,
                "text": "What is Consistent Hashing?",
                "keywords": ["load balancing", "nodes", "rehashing"],
                "answer": "A technique to minimize reorganization when nodes are added or removed in a distributed hash table.",
            },
            {
                "id": 8,
                "text": "What is a Bloom Filter?",
                "keywords": ["probabilistic", "set", "false-positive"],
                "answer": "A space-efficient probabilistic data structure used to check if an element is a member of a set.",
            },
            {
                "id": 9,
                "text": "Explain Dijkstra’s algorithm.",
                "keywords": ["shortest path", "graph", "greedy"],
                "answer": "Finds the shortest path between nodes in a weighted graph by always picking the nearest unvisited node.",
            },
            {
                "id": 10,
                "text": "Difference between process and thread?",
                "keywords": ["memory", "isolation", "ipc"],
                "answer": "Processes have independent memory; threads share memory of the parent process, making them lightweight.",
            },
            {
                "id": 11,
                "text": "How does Google handle load balancing?",
                "keywords": ["maglev", "traffic", "global"],
                "answer": "Uses Maglev, a distributed software load balancer that runs on commodity Linux servers.",
            },
            {
                "id": 12,
                "text": "What is the CAP Theorem?",
                "keywords": ["consistency", "availability", "partition"],
                "answer": "States that a distributed system can only provide two of three: Consistency, Availability, and Partition Tolerance.",
            },
            {
                "id": 13,
                "text": "Explain Tries.",
                "keywords": ["prefix", "autocomplete", "strings"],
                "answer": "An ordered tree structure used to store strings where keys are usually prefixes, ideal for search suggestions.",
            },
            {
                "id": 14,
                "text": "How to detect cycles in a graph?",
                "keywords": ["DFS", "visited", "recursion-stack"],
                "answer": "Use Depth First Search (DFS). If you visit a node currently in the recursion stack, a cycle exists.",
            },
            {
                "id": 15,
                "text": "What is HTTP/3 (QUIC)?",
                "keywords": ["UDP", "multiplexing", "latency"],
                "answer": "A protocol designed to reduce latency by using UDP instead of TCP for faster connection establishment.",
            },
            {
                "id": 16,
                "text": "What is an Inverted Index?",
                "keywords": ["indexing", "search", "mapping"],
                "answer": "A database index storing a mapping from content (words) to its locations in documents.",
            },
            {
                "id": 17,
                "text": "Explain Deadlock.",
                "keywords": ["locking", "resources", "circular-wait"],
                "answer": "A state where processes are blocked because each is waiting for a resource held by another.",
            },
            {
                "id": 18,
                "text": "What is a Site Reliability Engineer (SRE)?",
                "keywords": ["ops", "automation", "reliability"],
                "answer": "A discipline that incorporates aspects of software engineering and applies them to IT operations tasks.",
            },
            {
                "id": 19,
                "text": "Define Latency vs Throughput.",
                "keywords": ["time", "tasks", "performance"],
                "answer": "Latency is time per task; Throughput is total tasks completed in a given time period.",
            },
            {
                "id": 20,
                "text": "What is Borg?",
                "keywords": ["cluster", "kubernetes", "containers"],
                "answer": "Google's internal cluster manager that runs hundreds of thousands of jobs; the precursor to Kubernetes.",
            },
        ],
        "Amazon": [
            {
                "id": 21,
                "text": "What are the 16 Leadership Principles?",
                "keywords": ["culture", "customer", "ownership"],
                "answer": "Core values like Customer Obsession and Ownership that guide every decision at Amazon.",
            },
            {
                "id": 22,
                "text": "How would you design an inventory system?",
                "keywords": ["real-time", "microservices", "dynamodb"],
                "answer": "Use a microservices approach with DynamoDB for low-latency stock tracking across multiple warehouses.",
            },
            {
                "id": 23,
                "text": "Difference between SQL and NoSQL?",
                "keywords": ["schema", "relational", "scaling"],
                "answer": "SQL is relational with fixed schemas; NoSQL is non-relational and scales horizontally easily.",
            },
            {
                "id": 24,
                "text": "What is AWS S3?",
                "keywords": ["object-storage", "buckets", "durability"],
                "answer": "Simple Storage Service used for object storage, designed for 99.999999999% durability.",
            },
            {
                "id": 25,
                "text": "Explain Horizontal vs Vertical Scaling.",
                "keywords": ["nodes", "ram", "cpu"],
                "answer": "Vertical is adding power to one machine; Horizontal is adding more machines to the network.",
            },
            {
                "id": 26,
                "text": "What is a Microservices architecture?",
                "keywords": ["decoupled", "api", "independent"],
                "answer": "Building an app as a suite of small, independent services that communicate via APIs.",
            },
            {
                "id": 27,
                "text": "What are 'Two-Pizza Teams'?",
                "keywords": ["agility", "small-teams", "speed"],
                "answer": "A rule that teams should be small enough to be fed by two pizzas to ensure agility and communication.",
            },
            {
                "id": 28,
                "text": "Explain DynamoDB.",
                "keywords": ["nosql", "key-value", "serverless"],
                "answer": "A fully managed NoSQL database providing single-digit millisecond performance at any scale.",
            },
            {
                "id": 29,
                "text": "How to handle a 'Thundering Herd'?",
                "keywords": ["caching", "jitter", "backoff"],
                "answer": "Use exponential backoff with jitter and cache-aside patterns to prevent database overload.",
            },
            {
                "id": 30,
                "text": "What is the 'Bias for Action' principle?",
                "keywords": ["speed", "risk", "reversibility"],
                "answer": "Speed matters. Many decisions are reversible and don't need extensive study; just act.",
            },
            {
                "id": 31,
                "text": "Difference between SQS and SNS?",
                "keywords": ["queue", "pub-sub", "push-pull"],
                "answer": "SQS is a message queue (pull); SNS is a notification service (push).",
            },
            {
                "id": 32,
                "text": "Explain AWS Lambda.",
                "keywords": ["serverless", "events", "compute"],
                "answer": "A serverless compute service that runs code in response to triggers without managing servers.",
            },
            {
                "id": 33,
                "text": "What is a CDN?",
                "keywords": ["edge", "latency", "cloudfront"],
                "answer": "A Content Delivery Network that serves static files from servers geographically closest to the user.",
            },
            {
                "id": 34,
                "text": "Define 'Customer Obsession'.",
                "keywords": ["backwards", "trust", "feedback"],
                "answer": "Starting with the customer's needs and working backwards to invent on their behalf.",
            },
            {
                "id": 35,
                "text": "What is IAM?",
                "keywords": ["security", "access", "roles"],
                "answer": "Identity and Access Management—used to securely control access to AWS resources.",
            },
            {
                "id": 36,
                "text": "Explain Optimistic Locking.",
                "keywords": ["versioning", "concurrency", "db"],
                "answer": "Checking if a record has changed (via version numbers) before allowing an update to save.",
            },
            {
                "id": 37,
                "text": "What is Amazon Redshift?",
                "keywords": ["warehouse", "analytics", "olap"],
                "answer": "A fast, fully managed data warehouse that makes it simple to analyze data using SQL.",
            },
            {
                "id": 38,
                "text": "How does Amazon handle Prime Day traffic?",
                "keywords": ["autoscaling", "queuing", "provisioning"],
                "answer": "Utilizing massive auto-scaling groups, CDNs, and SQS to decouple and scale heavy traffic.",
            },
            {
                "id": 39,
                "text": "What is VPC?",
                "keywords": ["networking", "private-cloud", "isolation"],
                "answer": "Virtual Private Cloud—allows you to launch AWS resources into a virtual network you've defined.",
            },
            {
                "id": 40,
                "text": "Define 'Dive Deep' principle.",
                "keywords": ["details", "metrics", "root-cause"],
                "answer": "Leaders operate at all levels and stay connected to the details, auditing frequently.",
            },
        ],
        "Microsoft": [
            {
                "id": 41,
                "text": "Explain SOLID principles.",
                "keywords": ["design", "oop", "clean-code"],
                "answer": "Five design principles (Single Responsibility, Open/Closed, etc.) to make software flexible and maintainable.",
            },
            {
                "id": 42,
                "text": "Difference between Mutex and Semaphore?",
                "keywords": ["locking", "threads", "sync"],
                "answer": "Mutex is a lock (one at a time); Semaphore is a signaling mechanism for multiple threads.",
            },
            {
                "id": 43,
                "text": "What is the .NET CLR?",
                "keywords": ["runtime", "bytecode", "jit"],
                "answer": "The Common Language Runtime—the virtual machine that manages the execution of .NET programs.",
            },
            {
                "id": 44,
                "text": "What is Dependency Injection?",
                "keywords": ["ioc", "decoupling", "testing"],
                "answer": "A pattern where an object receives its dependencies from an external source rather than creating them.",
            },
            {
                "id": 45,
                "text": "Difference between Abstract Class and Interface?",
                "keywords": ["inheritance", "contract", "oop"],
                "answer": "Abstract classes can have state and methods; Interfaces define a contract with no state.",
            },
            {
                "id": 46,
                "text": "How does Azure handle High Availability?",
                "keywords": ["cloud", "redundancy", "availability-zones"],
                "answer": "Using Availability Sets and Zones to ensure services remain up during hardware or data center failures.",
            },
            {
                "id": 47,
                "text": "What is a Deadlock?",
                "keywords": ["os", "resources", "locking"],
                "answer": "A state where two or more processes are blocked waiting for resources held by each other.",
            },
            {
                "id": 48,
                "text": "Explain Garbage Collection in C#.",
                "keywords": ["memory", "heap", "automatic"],
                "answer": "An automatic manager that reclaims memory from objects that are no longer being used.",
            },
            {
                "id": 49,
                "text": "What is a Singleton Pattern?",
                "keywords": ["design-pattern", "instance", "static"],
                "answer": "Ensures a class has only one instance and provides a global point of access to it.",
            },
            {
                "id": 50,
                "text": "How to find the middle of a Linked List in one pass?",
                "keywords": ["pointers", "algorithm", "speed"],
                "answer": "Use two pointers: a 'slow' one moving one step and a 'fast' one moving two steps.",
            },
            {
                "id": 51,
                "text": "What is an Index in SQL?",
                "keywords": ["db", "performance", "b-tree"],
                "answer": "A data structure that improves the speed of data retrieval at the cost of storage and write speed.",
            },
            {
                "id": 52,
                "text": "What is a Microservice?",
                "keywords": ["architecture", "scaling", "api"],
                "answer": "An autonomous service that handles a specific business function and communicates via light APIs.",
            },
            {
                "id": 53,
                "text": "Explain Async/Await.",
                "keywords": ["concurrency", "non-blocking", "tasks"],
                "answer": "Keywords used to write asynchronous code that looks and behaves like synchronous code.",
            },
            {
                "id": 54,
                "text": "What is the GAC?",
                "keywords": ["net", "versioning", "shared-assemblies"],
                "answer": "The Global Assembly Cache—a machine-wide cache for shared CLI assemblies.",
            },
            {
                "id": 55,
                "text": "Describe a B-Tree.",
                "keywords": ["db", "balanced-tree", "search"],
                "answer": "A self-balancing tree that maintains sorted data and allows for efficient search and insertion.",
            },
            {
                "id": 56,
                "text": "Difference between Stack and Heap?",
                "keywords": ["memory", "static", "dynamic"],
                "answer": "Stack is fast/static; Heap is for dynamic memory allocation and is managed by GC.",
            },
            {
                "id": 57,
                "text": "What is a RESTful API?",
                "keywords": ["web", "http", "stateless"],
                "answer": "An API that uses HTTP methods (GET, POST, etc.) and is stateless by design.",
            },
            {
                "id": 58,
                "text": "Explain Polymorphism.",
                "keywords": ["oop", "overloading", "overriding"],
                "answer": "The ability of an object to take on many forms, allowing one interface for multiple data types.",
            },
            {
                "id": 59,
                "text": "What is LINQ?",
                "keywords": ["query", "c#", "syntax"],
                "answer": "Language Integrated Query—allows querying databases or collections directly within C# code.",
            },
            {
                "id": 60,
                "text": "What is the 'using' statement in C#?",
                "keywords": ["resource", "disposable", "cleanup"],
                "answer": "Ensures that IDisposable objects are cleaned up properly once they go out of scope.",
            },
        ],
        "Meta": [
            {
                "id": 61,
                "text": "Design a News Feed.",
                "keywords": ["scaling", "fan-out", "real-time"],
                "answer": "Requires a load balancer, feed service, and a fan-out approach to deliver updates to followers.",
            },
            {
                "id": 62,
                "text": "How does React's Virtual DOM work?",
                "keywords": ["frontend", "diffing", "performance"],
                "answer": "It keeps a lightweight copy of the DOM, calculates the difference, and updates only the changed parts.",
            },
            {
                "id": 63,
                "text": "Explain GraphQL vs REST.",
                "keywords": ["api", "fetching", "over-fetching"],
                "answer": "GraphQL lets clients request exactly what they need in one call; REST uses multiple endpoints.",
            },
            {
                "id": 64,
                "text": "How to handle privacy settings at scale?",
                "keywords": ["access-control", "security", "privacy-engine"],
                "answer": "Using a centralized engine to check permissions for every object before it is served.",
            },
            {
                "id": 65,
                "text": "What is Sharding?",
                "keywords": ["db", "scaling", "partitioning"],
                "answer": "Splitting a large database into smaller, faster parts called shards across multiple servers.",
            },
            {
                "id": 66,
                "text": "Explain 'Fan-out'.",
                "keywords": ["delivery", "social", "messaging"],
                "answer": "The process of pushing a single post to thousands of followers' feeds simultaneously.",
            },
            {
                "id": 67,
                "text": "What is 'Flux' architecture?",
                "keywords": ["frontend", "data-flow", "state"],
                "answer": "An architecture pattern for React that enforces a unidirectional data flow.",
            },
            {
                "id": 68,
                "text": "How to find 'Mutual Friends'?",
                "keywords": ["graph", "intersection", "algorithm"],
                "answer": "Represent friends as sets and perform a mathematical intersection of two users' sets.",
            },
            {
                "id": 69,
                "text": "What is PyTorch?",
                "keywords": ["ai", "ml", "meta"],
                "answer": "An open-source ML library used for computer vision and natural language processing.",
            },
            {
                "id": 70,
                "text": "Explain 'Optimistic UI'.",
                "keywords": ["ux", "latency", "frontend"],
                "answer": "Updating the UI immediately before the server responds, then rolling back if the request fails.",
            },
            {
                "id": 71,
                "text": "What is a CDN?",
                "keywords": ["caching", "edge", "latency"],
                "answer": "Distributed servers that deliver content faster by hosting it closer to the user's location.",
            },
            {
                "id": 72,
                "text": "How does Meta store billions of images?",
                "keywords": ["haystack", "f4", "efficiency"],
                "answer": "Using Haystack for new photos and F4 for older 'warm' storage to save space.",
            },
            {
                "id": 73,
                "text": "What is a Hash Map collision?",
                "keywords": ["ds", "hashing", "chaining"],
                "answer": "When two keys produce the same hash. Solved by chaining (linked lists) or open addressing.",
            },
            {
                "id": 74,
                "text": "Stateless vs Stateful?",
                "keywords": ["backend", "scaling", "session"],
                "answer": "Stateless doesn't store client data on server; Stateful does. Stateless is easier to scale.",
            },
            {
                "id": 75,
                "text": "What is Memcached?",
                "keywords": ["cache", "speed", "scaling"],
                "answer": "A distributed memory caching system used to speed up dynamic web apps by reducing DB load.",
            },
            {
                "id": 76,
                "text": "How to prevent XSS?",
                "keywords": ["security", "sanitization", "javascript"],
                "answer": "Sanitize user input and use frameworks like React that escape content by default.",
            },
            {
                "id": 77,
                "text": "What is Rate Limiting?",
                "keywords": ["security", "api", "protection"],
                "answer": "Restricting the number of requests a user can make to prevent API abuse.",
            },
            {
                "id": 78,
                "text": "Hash Table vs BST?",
                "keywords": ["ds", "complexity", "search"],
                "answer": "Hash Tables are O(1) but unsorted; BSTs are O(log n) and keep data sorted.",
            },
            {
                "id": 79,
                "text": "Define 'Move Fast' culture.",
                "keywords": ["iteration", "speed", "engineering"],
                "answer": "Encouraging rapid development and deployment to learn and iterate quickly.",
            },
            {
                "id": 80,
                "text": "Purpose of a Message Queue?",
                "keywords": ["async", "decoupling", "kafka"],
                "answer": "Allows parts of a system to communicate asynchronously and buffer high traffic spikes.",
            },
        ],
        "Apple": [
            {
                "id": 81,
                "text": "What is ARC?",
                "keywords": ["memory", "swift", "ios"],
                "answer": "Automatic Reference Counting—manages memory by tracking and managing the life of objects.",
            },
            {
                "id": 82,
                "text": "Struct vs Class in Swift?",
                "keywords": ["value-type", "reference-type", "ios"],
                "answer": "Structs are copied (value type); Classes are shared (reference type).",
            },
            {
                "id": 83,
                "text": "How does the iOS Sandbox work?",
                "keywords": ["security", "isolation", "privacy"],
                "answer": "Restricts an app's access to files and resources to prevent cross-app interference.",
            },
            {
                "id": 84,
                "text": "What is GCD?",
                "keywords": ["concurrency", "threads", "async"],
                "answer": "Grand Central Dispatch—manages concurrent operations on multi-core hardware.",
            },
            {
                "id": 85,
                "text": "Explain the Delegate pattern.",
                "keywords": ["design-pattern", "communication", "protocols"],
                "answer": "Allows one object to act on behalf of another or communicate back to it.",
            },
            {
                "id": 86,
                "text": "Frame vs Bounds?",
                "keywords": ["ui", "view", "coordinates"],
                "answer": "Frame is location in superview; Bounds is location in its own coordinate system.",
            },
            {
                "id": 87,
                "text": "What is SwiftUI?",
                "keywords": ["declarative", "ui", "framework"],
                "answer": "Apple's modern way to build user interfaces across all platforms using Swift.",
            },
            {
                "id": 88,
                "text": "What is Dynamic Dispatch?",
                "keywords": ["runtime", "polymorphism", "swift"],
                "answer": "The process of selecting which implementation of a polymorphic operation to call at runtime.",
            },
            {
                "id": 89,
                "text": "What is a Closure?",
                "keywords": ["functional", "swift", "blocks"],
                "answer": "A self-contained block of functionality that can be passed around and used in code.",
            },
            {
                "id": 90,
                "text": "How to handle memory leaks in iOS?",
                "keywords": ["instruments", "strong-cycles", "weak"],
                "answer": "Using weak/unowned references to break cycles and Instruments to profile leaks.",
            },
            {
                "id": 91,
                "text": "What is an Optional?",
                "keywords": ["safety", "null", "nil"],
                "answer": "A type that can hold either a value or 'nil' to represent the absence of a value.",
            },
            {
                "id": 92,
                "text": "Importance of 'Main' thread?",
                "keywords": ["ui", "performance", "ios"],
                "answer": "All UI updates must happen on the main thread to keep the interface responsive.",
            },
            {
                "id": 93,
                "text": "What is LLVM?",
                "keywords": ["compiler", "backend", "performance"],
                "answer": "A compiler infrastructure used to optimize and generate machine-native code.",
            },
            {
                "id": 94,
                "text": "What is a Protocol?",
                "keywords": ["interface", "contract", "swift"],
                "answer": "A blueprint of methods or properties that a class or struct must implement.",
            },
            {
                "id": 95,
                "text": "Explain Core Data.",
                "keywords": ["storage", "persistence", "framework"],
                "answer": "A framework used to manage the data layer and object graph of an application.",
            },
            {
                "id": 96,
                "text": "Define App Life Cycle.",
                "keywords": ["state", "ios", "background"],
                "answer": "The sequence of states an app goes through: Not Running, Inactive, Active, Background.",
            },
            {
                "id": 97,
                "text": "Method Swizzling?",
                "keywords": ["runtime", "objective-c", "dynamic"],
                "answer": "Changing the implementation of a method at runtime, common in Objective-C.",
            },
            {
                "id": 98,
                "text": "Weak vs Unowned?",
                "keywords": ["memory", "nil", "safety"],
                "answer": "Weak can become nil; Unowned assumes the reference will never be nil while in use.",
            },
            {
                "id": 99,
                "text": "What is a Singleton in iOS?",
                "keywords": ["shared", "instance", "global"],
                "answer": "Ensuring a class has only one instance, often accessed via 'shared' properties.",
            },
            {
                "id": 100,
                "text": "SceneDelegate vs AppDelegate?",
                "keywords": ["ios13", "ui-lifecycle", "windows"],
                "answer": "AppDelegate handles app events; SceneDelegate handles UI-level events for multiple windows.",
            },
        ],
        "Zoho": [
            {
                "id": 101,
                "text": "Class vs Object?",
                "keywords": ["oop", "blueprint", "basics"],
                "answer": "Class is a template; Object is a physical instance of that template.",
            },
            {
                "id": 102,
                "text": "Overloading vs Overriding?",
                "keywords": ["polymorphism", "runtime", "compile-time"],
                "answer": "Overloading is same name/different params; Overriding is same name/params in subclass.",
            },
            {
                "id": 103,
                "text": "Reverse a string without built-ins?",
                "keywords": ["algorithm", "string", "loop"],
                "answer": "Iterate backwards from the length-1 to 0 and append each char to a new string.",
            },
            {
                "id": 104,
                "text": "Use of 'this' keyword?",
                "keywords": ["java", "reference", "current-instance"],
                "answer": "Refers to the current object in a method or constructor.",
            },
            {
                "id": 105,
                "text": "Stack vs Queue?",
                "keywords": ["ds", "lifo", "fifo"],
                "answer": "Stack is Last-In-First-Out; Queue is First-In-First-Out.",
            },
            {
                "id": 106,
                "text": "What is a Primary Key?",
                "keywords": ["db", "sql", "unique"],
                "answer": "A field that uniquely identifies each record in a database table.",
            },
            {
                "id": 107,
                "text": "Explain Encapsulation.",
                "keywords": ["oop", "security", "private"],
                "answer": "Wrapping data and methods into a single unit and restricting access with private modifiers.",
            },
            {
                "id": 108,
                "text": "What is an Abstract Class?",
                "keywords": ["oop", "inheritance", "contract"],
                "answer": "A class that cannot be instantiated and may contain methods without bodies.",
            },
            {
                "id": 109,
                "text": "ArrayList vs LinkedList?",
                "keywords": ["java", "performance", "array"],
                "answer": "ArrayList is fast for access; LinkedList is fast for adding/removing items.",
            },
            {
                "id": 110,
                "text": "Garbage Collection?",
                "keywords": ["memory", "automatic", "java"],
                "answer": "The process where JVM automatically deletes unused objects to free memory.",
            },
            {
                "id": 111,
                "text": "Static Variable?",
                "keywords": ["memory", "shared", "class-level"],
                "answer": "A variable shared by all instances of a class; it belongs to the class itself.",
            },
            {
                "id": 112,
                "text": "Exception Handling?",
                "keywords": ["try-catch", "errors", "runtime"],
                "answer": "A mechanism to handle runtime errors so the program flow continues.",
            },
            {
                "id": 113,
                "text": "SQL Joins?",
                "keywords": ["sql", "tables", "query"],
                "answer": "Used to combine data from two or more tables based on related columns.",
            },
            {
                "id": 114,
                "text": "What is a Constructor?",
                "keywords": ["initialization", "oop", "basics"],
                "answer": "A special method used to initialize an object when it is created.",
            },
            {
                "id": 115,
                "text": "Final Keyword?",
                "keywords": ["restriction", "constant", "java"],
                "answer": "Used to make variables constant, methods non-overridable, and classes non-inheritable.",
            },
            {
                "id": 116,
                "text": "Find 2nd largest in array?",
                "keywords": ["algorithm", "sorting", "loop"],
                "answer": "Iterate once while maintaining the largest and second-largest values.",
            },
            {
                "id": 117,
                "text": "Inheritance?",
                "keywords": ["oop", "reuse", "parent-child"],
                "answer": "Where a child class acquires properties and behaviors from a parent class.",
            },
            {
                "id": 118,
                "text": "== vs .equals()?",
                "keywords": ["java", "comparison", "values"],
                "answer": "== checks memory address; .equals() checks the actual content/value.",
            },
            {
                "id": 119,
                "text": "Foreign Key?",
                "keywords": ["db", "sql", "integrity"],
                "answer": "A field that links two tables together by referencing a primary key.",
            },
            {
                "id": 120,
                "text": "Wrapper Class?",
                "keywords": ["java", "primitive", "objects"],
                "answer": "Classes that allow primitive data types to be treated as objects (e.g., Integer).",
            },
        ],
        "TCS": [
            {
                "id": 121,
                "text": "What is SDLC?",
                "keywords": ["software", "process", "waterfall"],
                "answer": "Software Development Life Cycle—the process of planning, building, and testing software.",
            },
            {
                "id": 122,
                "text": "4 pillars of OOPS?",
                "keywords": ["theory", "oop", "pillars"],
                "answer": "Encapsulation, Abstraction, Inheritance, and Polymorphism.",
            },
            {
                "id": 123,
                "text": "C vs C++?",
                "keywords": ["procedural", "oop", "basics"],
                "answer": "C is procedural; C++ supports object-oriented programming concepts.",
            },
            {
                "id": 124,
                "text": "Define DBMS.",
                "keywords": ["sql", "basics", "storage"],
                "answer": "Software used to manage and retrieve data from databases efficiently.",
            },
            {
                "id": 125,
                "text": "Compiler vs Interpreter?",
                "keywords": ["translation", "performance", "basics"],
                "answer": "Compiler translates code all at once; Interpreter translates line-by-line.",
            },
            {
                "id": 126,
                "text": "SQL Join types?",
                "keywords": ["sql", "query", "tables"],
                "answer": "Inner, Left, Right, and Full joins for combining table data.",
            },
            {
                "id": 127,
                "text": "What is a Pointer?",
                "keywords": ["memory", "c", "address"],
                "answer": "A variable that stores the memory address of another variable.",
            },
            {
                "id": 128,
                "text": "Operating System?",
                "keywords": ["hardware", "software", "interface"],
                "answer": "Software that manages hardware resources and provides services for programs.",
            },
            {
                "id": 129,
                "text": "Call by Value vs Reference?",
                "keywords": ["functions", "memory", "params"],
                "answer": "Value passes a copy; Reference passes the actual memory address.",
            },
            {
                "id": 130,
                "text": "Primary Key?",
                "keywords": ["sql", "db", "unique"],
                "answer": "A unique identifier for each row in a database table.",
            },
            {
                "id": 131,
                "text": "RAM vs ROM?",
                "keywords": ["volatile", "memory", "basics"],
                "answer": "RAM is temporary/volatile; ROM is permanent/non-volatile.",
            },
            {
                "id": 132,
                "text": "Normalization?",
                "keywords": ["db", "redundancy", "sql"],
                "answer": "Organizing database fields to reduce data redundancy and dependency.",
            },
            {
                "id": 133,
                "text": "Role of 'Main'?",
                "keywords": ["execution", "basics", "entry-point"],
                "answer": "The starting point where program execution begins.",
            },
            {
                "id": 134,
                "text": "Local vs Global variables?",
                "keywords": ["scope", "memory", "basics"],
                "answer": "Local is inside a function; Global is accessible throughout the program.",
            },
            {
                "id": 135,
                "text": "What is Abstraction?",
                "keywords": ["oop", "theory", "complexity"],
                "answer": "Hiding internal details and showing only necessary functionality to the user.",
            },
            {
                "id": 136,
                "text": "Define an Array.",
                "keywords": ["ds", "index", "memory"],
                "answer": "A collection of similar items stored in contiguous memory locations.",
            },
            {
                "id": 137,
                "text": "What is a Bug?",
                "keywords": ["qa", "testing", "error"],
                "answer": "A flaw in a program that causes it to behave unexpectedly.",
            },
            {
                "id": 138,
                "text": "IP Address role?",
                "keywords": ["networking", "internet", "basics"],
                "answer": "A unique identifier for a device on a network using Internet Protocol.",
            },
            {
                "id": 139,
                "text": "Agile Methodology?",
                "keywords": ["process", "iterative", "software"],
                "answer": "A project management approach based on iterative development and feedback.",
            },
            {
                "id": 140,
                "text": "Static vs Dynamic?",
                "keywords": ["memory", "allocation", "basics"],
                "answer": "Static is at compile-time; Dynamic is at run-time.",
            },
        ],
        "Infosys": [
            {
                "id": 141,
                "text": "What is STLC?",
                "keywords": ["qa", "testing", "phases"],
                "answer": "Software Testing Life Cycle—specific activities conducted during testing.",
            },
            {
                "id": 142,
                "text": "Multi-threading?",
                "keywords": ["os", "performance", "concurrency"],
                "answer": "CPU executing multiple threads concurrently to improve performance.",
            },
            {
                "id": 143,
                "text": "List vs Set?",
                "keywords": ["java", "ds", "collection"],
                "answer": "List allows duplicates/ordered; Set is unique/unordered.",
            },
            {
                "id": 144,
                "text": "Final vs Finally?",
                "keywords": ["java", "keywords", "cleanup"],
                "answer": "Final is a restriction; Finally is a block for cleanup in try-catch.",
            },
            {
                "id": 145,
                "text": "Cloud computing?",
                "keywords": ["internet", "it", "services"],
                "answer": "Delivery of compute, storage, and database services over the internet.",
            },
            {
                "id": 146,
                "text": "Find 2nd highest salary SQL?",
                "keywords": ["sql", "query", "db"],
                "answer": "SELECT MAX(Salary) FROM Employee WHERE Salary < (SELECT MAX(Salary) FROM Employee);",
            },
            {
                "id": 147,
                "text": "Unit Testing?",
                "keywords": ["qa", "code", "basics"],
                "answer": "Testing individual units of source code to determine if they are fit for use.",
            },
            {
                "id": 148,
                "text": "MVC Architecture?",
                "keywords": ["design", "web", "pattern"],
                "answer": "Model-View-Controller pattern used to separate logic, UI, and control.",
            },
            {
                "id": 149,
                "text": "GET vs POST?",
                "keywords": ["http", "web", "api"],
                "answer": "GET is for retrieval/URL visible; POST is for sending data/body enclosed.",
            },
            {
                "id": 150,
                "text": "What is a Schema?",
                "keywords": ["db", "sql", "structure"],
                "answer": "The formal description of the structure of a database.",
            },
            {
                "id": 151,
                "text": "Polymorphism?",
                "keywords": ["oop", "flexibility", "basics"],
                "answer": "The ability of a single interface to represent different underlying forms.",
            },
            {
                "id": 152,
                "text": "JVM role?",
                "keywords": ["java", "bytecode", "runtime"],
                "answer": "Executes Java bytecode and provides a platform-independent environment.",
            },
            {
                "id": 153,
                "text": "Delete vs Truncate?",
                "keywords": ["sql", "db", "commands"],
                "answer": "Delete can be filtered/rolled back; Truncate is faster/removes all rows.",
            },
            {
                "id": 154,
                "text": "Regression Testing?",
                "keywords": ["qa", "maintenance", "software"],
                "answer": "Testing to ensure that changes haven't broken existing functionality.",
            },
            {
                "id": 155,
                "text": "Interface vs Abstract?",
                "keywords": ["oop", "contract", "java"],
                "answer": "Interface is a pure contract; Abstract class can have partial logic.",
            },
            {
                "id": 156,
                "text": "White vs Black box?",
                "keywords": ["qa", "testing", "code-visibility"],
                "answer": "Black box tests functionality; White box tests internal code structure.",
            },
            {
                "id": 157,
                "text": "Static method?",
                "keywords": ["java", "memory", "class-level"],
                "answer": "Method that belongs to the class rather than an object instance.",
            },
            {
                "id": 158,
                "text": "What is a deadlock?",
                "keywords": ["os", "locking", "threads"],
                "answer": "Situation where two threads hold resources each other needs to proceed.",
            },
            {
                "id": 159,
                "text": "Primary Key vs Unique?",
                "keywords": ["sql", "db", "constraints"],
                "answer": "Primary key is unique/not null; Unique key can accept one null value.",
            },
            {
                "id": 160,
                "text": "Object-Oriented benefits?",
                "keywords": ["oop", "reuse", "maintainability"],
                "answer": "Modularity, code reuse, and easier maintenance of complex systems.",
            },
        ],
        "Wipro": [
            {
                "id": 161,
                "text": "Java vs JavaScript?",
                "keywords": ["programming", "web", "basics"],
                "answer": "Java is for backend/apps; JS is primarily for web interactivity.",
            },
            {
                "id": 162,
                "text": "Inheritance use?",
                "keywords": ["oop", "reuse", "logic"],
                "answer": "To reuse code from a parent class in a child class.",
            },
            {
                "id": 163,
                "text": "Friend function C++?",
                "keywords": ["cpp", "access", "private"],
                "answer": "A function that has access to private members of a class.",
            },
            {
                "id": 164,
                "text": "Database Index?",
                "keywords": ["db", "sql", "performance"],
                "answer": "Speeds up data retrieval operations on a database table.",
            },
            {
                "id": 165,
                "text": "While vs Do-while?",
                "keywords": ["loops", "basics", "conditions"],
                "answer": "While checks condition first; Do-while executes once before checking.",
            },
            {
                "id": 166,
                "text": "What is Recursion?",
                "keywords": ["programming", "logic", "basics"],
                "answer": "A function calling itself to solve smaller sub-problems.",
            },
            {
                "id": 167,
                "text": "OSI Model?",
                "keywords": ["networking", "layers", "basics"],
                "answer": "7 layers (Physical to Application) describing how data travels over a network.",
            },
            {
                "id": 168,
                "text": "Binary Search?",
                "keywords": ["algorithm", "sorting", "efficiency"],
                "answer": "Efficient search in sorted arrays by repeatedly halving the search interval.",
            },
            {
                "id": 169,
                "text": "Stored Procedure?",
                "keywords": ["sql", "db", "reuse"],
                "answer": "A group of SQL statements that can be saved and reused.",
            },
            {
                "id": 170,
                "text": "Struct vs Union?",
                "keywords": ["c", "memory", "allocation"],
                "answer": "Struct allocates memory for all members; Union shares one memory block.",
            },
            {
                "id": 171,
                "text": "Virtual Function?",
                "keywords": ["cpp", "polymorphism", "runtime"],
                "answer": "A function in a base class that can be overridden in a derived class.",
            },
            {
                "id": 172,
                "text": "Linked List?",
                "keywords": ["ds", "pointers", "basics"],
                "answer": "A sequence of nodes where each node points to the next.",
            },
            {
                "id": 173,
                "text": "Break statement?",
                "keywords": ["loops", "control", "basics"],
                "answer": "Used to terminate a loop or switch statement prematurely.",
            },
            {
                "id": 174,
                "text": "Normalization forms?",
                "keywords": ["db", "sql", "design"],
                "answer": "1NF, 2NF, 3NF—steps to reduce data redundancy.",
            },
            {
                "id": 175,
                "text": "Compiler role?",
                "keywords": ["programming", "basics", "machine-code"],
                "answer": "Converts high-level code into machine-readable format.",
            },
            {
                "id": 176,
                "text": "Call by Value?",
                "keywords": ["functions", "basics", "params"],
                "answer": "Passing a copy of data to a function so the original remains unchanged.",
            },
            {
                "id": 177,
                "text": "Constructor role?",
                "keywords": ["oop", "basics", "initialization"],
                "answer": "Initializes an object's properties when it is instantiated.",
            },
            {
                "id": 178,
                "text": "Define Polymorphism.",
                "keywords": ["oop", "flexibility", "theory"],
                "answer": "Taking many forms, enabling one interface for different data types.",
            },
            {
                "id": 179,
                "text": "SQL 'View'?",
                "keywords": ["sql", "db", "virtual-table"],
                "answer": "A virtual table based on the result-set of an SQL statement.",
            },
            {
                "id": 180,
                "text": "What is a Pointer?",
                "keywords": ["c", "memory", "address"],
                "answer": "A variable that holds the address of another variable.",
            },
        ],
        "Accenture": [
            {
                "id": 181,
                "text": "What is DevOps?",
                "keywords": ["it", "process", "automation"],
                "answer": "Combining software development and IT operations to speed up delivery.",
            },
            {
                "id": 182,
                "text": "Agile vs Waterfall?",
                "keywords": ["software", "process", "management"],
                "answer": "Agile is iterative and flexible; Waterfall is linear and rigid.",
            },
            {
                "id": 183,
                "text": "Big Data Vs Small Data?",
                "keywords": ["it", "analytics", "volume"],
                "answer": "Big Data handles massive volumes, variety, and velocity of data.",
            },
            {
                "id": 184,
                "text": "Automation Testing?",
                "keywords": ["qa", "efficiency", "software"],
                "answer": "Using tools to execute test cases automatically instead of manually.",
            },
            {
                "id": 185,
                "text": "Microservices benefits?",
                "keywords": ["architecture", "scaling", "speed"],
                "answer": "Independent deployment, technology flexibility, and easier scaling.",
            },
            {
                "id": 186,
                "text": "Internet of Things (IoT)?",
                "keywords": ["it", "hardware", "internet"],
                "answer": "Network of physical devices connected to the internet to share data.",
            },
            {
                "id": 187,
                "text": "Business Intelligence?",
                "keywords": ["data", "analytics", "strategy"],
                "answer": "Technologies for data analysis to support better business decision-making.",
            },
            {
                "id": 188,
                "text": "Data Warehousing?",
                "keywords": ["db", "analytics", "storage"],
                "answer": "Collecting data from various sources into one place for analysis.",
            },
            {
                "id": 189,
                "text": "Containerization?",
                "keywords": ["docker", "it", "deployment"],
                "answer": "Encapsulating an app and its dependencies into a single container.",
            },
            {
                "id": 190,
                "text": "Cloud Migration?",
                "keywords": ["it", "cloud", "strategy"],
                "answer": "The process of moving apps and data from on-premise to the cloud.",
            },
            {
                "id": 191,
                "text": "User Acceptance Testing (UAT)?",
                "keywords": ["qa", "software", "client"],
                "answer": "The final stage where the actual user tests the software.",
            },
            {
                "id": 192,
                "text": "Cybersecurity basics?",
                "keywords": ["it", "security", "protection"],
                "answer": "Protecting systems and networks from digital attacks.",
            },
            {
                "id": 193,
                "text": "Digital Transformation?",
                "keywords": ["it", "strategy", "business"],
                "answer": "Using technology to radically change how a business operates.",
            },
            {
                "id": 194,
                "text": "V-Model in testing?",
                "keywords": ["qa", "sdlc", "verification"],
                "answer": "A model where development and testing phases happen in parallel.",
            },
            {
                "id": 195,
                "text": "Blockchain?",
                "keywords": ["it", "ledger", "security"],
                "answer": "A distributed, immutable ledger for recording transactions securely.",
            },
            {
                "id": 196,
                "text": "SaaS vs PaaS?",
                "keywords": ["cloud", "services", "it"],
                "answer": "SaaS is software via web; PaaS is a platform for developers.",
            },
            {
                "id": 197,
                "text": "Firewall?",
                "keywords": ["it", "security", "networking"],
                "answer": "A security system that controls incoming and outgoing network traffic.",
            },
            {
                "id": 198,
                "text": "API role?",
                "keywords": ["it", "software", "communication"],
                "answer": "Set of rules allowing different software applications to talk to each other.",
            },
            {
                "id": 199,
                "text": "SDLC Waterfall phases?",
                "keywords": ["software", "process", "planning"],
                "answer": "Requirement, Design, Implementation, Testing, Deployment, Maintenance.",
            },
            {
                "id": 200,
                "text": "What is a 'Bug'?",
                "keywords": ["qa", "software", "error"],
                "answer": "An error in software that produces an incorrect or unexpected result.",
            },
        ],
        "Zomato": [
            {
                "text": "How do you handle real-time location tracking for thousands of delivery partners?",
                "answer": "Using WebSockets for real-time updates and Geo-hashing for location indexing.",
                "keywords": ["websocket", "geohash", "real-time"],
            },
            {
                "text": "Explain the database schema for a multi-restaurant food delivery system.",
                "answer": "Requires tables for Restaurants, Menu Items, Users, Orders, and Delivery Partners with foreign key relations.",
                "keywords": ["schema", "foreign key", "normalization"],
            },
            {
                "text": "How to handle high traffic during peak lunch/dinner hours?",
                "answer": "Load balancing, horizontal scaling, and caching popular menu items using Redis.",
                "keywords": ["load balancing", "redis", "scaling"],
            },
            {
                "text": "Explain the concept of 'surge pricing' logic.",
                "answer": "Dynamic pricing based on high demand and low supply (delivery partners) in a specific area.",
                "keywords": ["dynamic pricing", "demand", "supply"],
            },
            {
                "text": "How would you handle orders that are not picked up by any delivery partner?",
                "answer": "Using an escalation algorithm that increases the payout or re-assigns the order to a different zone.",
                "keywords": ["escalation", "algorithm", "payout"],
            },
            {
                "text": "What is the role of a Content Delivery Network (CDN) in Zomato?",
                "answer": "To serve static assets like restaurant images and UI components quickly to users globally.",
                "keywords": ["cdn", "static", "images"],
            },
            {
                "text": "How do you ensure data consistency across multiple microservices?",
                "answer": "Using Distributed Transactions or the Sagas pattern to manage long-running business processes.",
                "keywords": ["sagas", "consistency", "distributed"],
            },
            {
                "text": "What is Rate Limiting and why is it used?",
                "answer": "Preventing API abuse by limiting the number of requests a user can make in a specific timeframe.",
                "keywords": ["rate limiting", "api", "abuse"],
            },
            {
                "text": "Explain the importance of A/B testing for UI changes.",
                "answer": "Comparing two versions of a page to see which one performs better in terms of user conversion.",
                "keywords": ["a/b testing", "conversion", "user"],
            },
            {
                "text": "How do you handle sensitive user data like phone numbers?",
                "answer": "Using encryption at rest and transit, and masking the data in logs.",
                "keywords": ["encryption", "masking", "sensitive"],
            },
            {
                "text": "What is the use of ElasticSearch in Zomato?",
                "answer": "To provide fast, full-text search capabilities for finding restaurants and dishes.",
                "keywords": ["elasticsearch", "search", "indexing"],
            },
            {
                "text": "How do you manage restaurant menus that change frequently?",
                "answer": "Using a NoSQL database like MongoDB for flexible schema and fast updates.",
                "keywords": ["nosql", "mongodb", "schema"],
            },
            {
                "text": "What is the difference between monolithic and microservices architecture?",
                "answer": "Monolithic is a single unit, while microservices are decentralized, independent services.",
                "keywords": ["monolithic", "microservices", "decentralized"],
            },
            {
                "text": "How do you handle payment failures on the user side?",
                "answer": "Implementing retry logic and providing clear error messages with alternative payment options.",
                "keywords": ["retry", "failure", "payment"],
            },
            {
                "text": "Explain the concept of 'Cold Start' in AWS Lambda (Serverless).",
                "answer": "The delay when a function is invoked after being idle for a while as the environment initializes.",
                "keywords": ["cold start", "lambda", "serverless"],
            },
            {
                "text": "How do you optimize SQL queries for large datasets?",
                "answer": "Using proper indexing, avoiding SELECT *, and analyzing query execution plans.",
                "keywords": ["indexing", "optimization", "sql"],
            },
            {
                "text": "What is the purpose of Docker in development?",
                "answer": "To package applications into containers that run consistently across different environments.",
                "keywords": ["docker", "containers", "consistency"],
            },
            {
                "text": "How do you implement a referral system logic?",
                "answer": "By generating unique codes and using atomic updates to credit both the referrer and referee.",
                "keywords": ["referral", "atomic", "credit"],
            },
            {
                "text": "What are the benefits of using GraphQL over REST?",
                "answer": "Clients can request exactly the data they need, reducing over-fetching and under-fetching.",
                "keywords": ["graphql", "rest", "fetching"],
            },
            {
                "text": "How do you handle fraud detection in orders?",
                "answer": "Using ML models to analyze patterns like rapid-fire orders or unusual location jumps.",
                "keywords": ["fraud", "ml", "detection"],
            },
        ],
        "Swiggy": [
            {
                "text": "How would you implement a 'search nearby restaurants' feature?",
                "answer": "Using PostGIS or MongoDB's $near operator for geospatial queries.",
                "keywords": ["geospatial", "postgis", "mongodb"],
            },
            {
                "text": "What is the importance of a Message Queue in delivery apps?",
                "answer": "To handle asynchronous tasks like sending notifications or processing payments.",
                "keywords": ["message queue", "asynchronous", "rabbitmq", "kafka"],
            },
            {
                "text": "Explain Swiggy's 'Instamart' inventory management logic.",
                "answer": "Real-time stock tracking with low-latency updates using distributed databases.",
                "keywords": ["inventory", "real-time", "distributed"],
            },
            {
                "text": "How do you optimize delivery routes for multiple orders?",
                "answer": "Using the Traveling Salesman Problem (TSP) algorithms to find the shortest path.",
                "keywords": ["tsp", "route", "optimization"],
            },
            {
                "text": "What is the role of Redis in Swiggy's architecture?",
                "answer": "Used for session management, caching frequently ordered items, and real-time leaderboards.",
                "keywords": ["redis", "caching", "session"],
            },
            {
                "text": "How do you handle concurrency in order placements?",
                "answer": "Using database locks or optimistic concurrency control to ensure items don't oversell.",
                "keywords": ["concurrency", "locks", "database"],
            },
            {
                "text": "Explain the concept of 'Dead Letter Queues' (DLQ).",
                "answer": "A queue for messages that cannot be delivered or processed successfully.",
                "keywords": ["dlq", "messages", "failure"],
            },
            {
                "text": "How do you monitor system health in production?",
                "answer": "Using tools like Prometheus and Grafana for real-time metrics and alerting.",
                "keywords": ["prometheus", "grafana", "monitoring"],
            },
            {
                "text": "What is Circuit Breaker pattern?",
                "answer": "Preventing a service from repeatedly trying to execute an operation that is likely to fail.",
                "keywords": ["circuit breaker", "failure", "resilience"],
            },
            {
                "text": "How do you handle large file uploads (like restaurant logos)?",
                "answer": "Using multipart uploads directly to S3 buckets with pre-signed URLs.",
                "keywords": ["s3", "multipart", "upload"],
            },
            {
                "text": "What is the use of a Reverse Proxy like Nginx?",
                "answer": "Handling SSL termination, load balancing, and acting as a gateway for requests.",
                "keywords": ["nginx", "proxy", "load balancing"],
            },
            {
                "text": "Explain Blue-Green deployment strategy.",
                "answer": "Having two identical production environments to reduce downtime and risk during updates.",
                "keywords": ["blue-green", "deployment", "downtime"],
            },
            {
                "text": "How do you ensure high availability for your database?",
                "answer": "Implementing master-slave replication and automatic failover mechanisms.",
                "keywords": ["replication", "availability", "failover"],
            },
            {
                "text": "What is the purpose of unit testing in a large codebase?",
                "answer": "To verify that individual components work as expected and prevent regressions.",
                "keywords": ["unit test", "regression", "verification"],
            },
            {
                "text": "How do you handle API versioning?",
                "answer": "Using URL pathing (e.g., /v1/, /v2/) or header-based versioning.",
                "keywords": ["versioning", "api", "header"],
            },
            {
                "text": "Explain the concept of 'Infrastructure as Code' (IaC).",
                "answer": "Managing and provisioning infrastructure through machine-readable definition files (e.g., Terraform).",
                "keywords": ["iac", "terraform", "infrastructure"],
            },
            {
                "text": "How do you handle database migrations?",
                "answer": "Using tools like Flyway or Liquibase to apply versioned changes to the schema.",
                "keywords": ["migrations", "flyway", "schema"],
            },
            {
                "text": "What is the role of an API Gateway?",
                "answer": "Single entry point for all clients, handling authentication, routing, and rate limiting.",
                "keywords": ["gateway", "routing", "authentication"],
            },
            {
                "text": "How do you optimize frontend performance for Swiggy web?",
                "answer": "Code splitting, lazy loading images, and minimizing JavaScript bundles.",
                "keywords": ["optimization", "lazy loading", "splitting"],
            },
            {
                "text": "Explain the concept of 'Event Sourcing'.",
                "answer": "Storing the state of an application as a sequence of events rather than just the current state.",
                "keywords": ["event sourcing", "state", "events"],
            },
        ],
        "Paytm": [
            {
                "text": "How to ensure ACID properties in a financial transaction?",
                "answer": "Using database transactions (BEGIN, COMMIT, ROLLBACK) to ensure data integrity.",
                "keywords": ["acid", "transaction", "integrity"],
            },
            {
                "text": "Explain the security protocols used in UPI payments.",
                "answer": "End-to-end encryption, digital signatures, and 2-factor authentication.",
                "keywords": ["encryption", "upi", "authentication"],
            },
            {
                "text": "How do you handle double-spending problems in a digital wallet?",
                "answer": "Using optimistic locking or distributed locks to prevent concurrent balance updates.",
                "keywords": ["locking", "concurrency", "distributed lock"],
            },
            {
                "text": "What is the difference between Symmetric and Asymmetric encryption?",
                "answer": "Symmetric uses one key; Asymmetric uses a public-private key pair.",
                "keywords": ["symmetric", "asymmetric", "encryption"],
            },
            {
                "text": "How do you handle large-scale data processing for monthly statements?",
                "answer": "Using batch processing frameworks like Apache Spark or Hadoop.",
                "keywords": ["batch processing", "spark", "hadoop"],
            },
            {
                "text": "Explain the concept of 'Tokenization' in payments.",
                "answer": "Replacing sensitive card data with a non-sensitive equivalent, called a token.",
                "keywords": ["tokenization", "security", "card"],
            },
            {
                "text": "How do you implement a robust logging system for audits?",
                "answer": "Using the ELK stack (Elasticsearch, Logstash, Kibana) for centralized log management.",
                "keywords": ["elk", "logging", "audit"],
            },
            {
                "text": "What is PCI DSS compliance?",
                "answer": "A set of security standards for companies that handle branded credit cards.",
                "keywords": ["pci dss", "compliance", "security"],
            },
            {
                "text": "How do you handle bank server downtime during a transaction?",
                "answer": "Queuing the request and using automated reconciliation later to sync status.",
                "keywords": ["downtime", "reconciliation", "sync"],
            },
            {
                "text": "Explain the role of 'Webhooks' in payment integrations.",
                "answer": "Asynchronous notifications sent by the payment gateway to the merchant server.",
                "keywords": ["webhooks", "notifications", "integration"],
            },
            {
                "text": "What is an Idempotent API?",
                "answer": "An API where multiple identical requests have the same effect as a single request.",
                "keywords": ["idempotent", "api", "request"],
            },
            {
                "text": "How do you scale a database that receives millions of writes per second?",
                "answer": "Using Sharding, NoSQL databases, or write-heavy specialized stores.",
                "keywords": ["scaling", "sharding", "writes"],
            },
            {
                "text": "What is a 'Hot Wallet' vs 'Cold Wallet'?",
                "answer": "Hot wallets are connected to the internet; cold wallets are offline for security.",
                "keywords": ["hot wallet", "cold wallet", "security"],
            },
            {
                "text": "How do you prevent SQL Injection in your code?",
                "answer": "Using prepared statements and parameterized queries.",
                "keywords": ["sql injection", "prepared statements", "security"],
            },
            {
                "text": "Explain 'Two-Factor Authentication' (2FA).",
                "answer": "Requiring two different forms of identification before giving access (e.g., password + OTP).",
                "keywords": ["2fa", "otp", "authentication"],
            },
            {
                "text": "How do you manage secrets (API keys, DB passwords) securely?",
                "answer": "Using secret management tools like HashiCorp Vault or AWS Secrets Manager.",
                "keywords": ["secrets", "vault", "security"],
            },
            {
                "text": "What is the purpose of a Load Balancer?",
                "answer": "Distributing incoming network traffic across multiple servers to ensure reliability.",
                "keywords": ["load balancer", "traffic", "reliability"],
            },
            {
                "text": "Explain the concept of 'Latency' and how to reduce it.",
                "answer": "The time delay in data transfer; reduced by caching and optimizing network paths.",
                "keywords": ["latency", "caching", "performance"],
            },
            {
                "text": "What is the CAP Theorem?",
                "answer": "A distributed system can only provide two of three: Consistency, Availability, Partition Tolerance.",
                "keywords": ["cap theorem", "distributed", "consistency"],
            },
            {
                "text": "How do you handle 'Race Conditions' in code?",
                "answer": "Using synchronization, mutexes, or atomic variables.",
                "keywords": ["race condition", "mutex", "atomic"],
            },
        ],
        "PhonePe": [
            {
                "text": "What is the role of Microservices in a high-volume payment app?",
                "answer": "Decoupling services like Auth, Payment, and Rewards for better fault tolerance.",
                "keywords": ["microservices", "decoupling", "fault tolerance"],
            },
            {
                "text": "How do you handle payment timeout scenarios?",
                "answer": "Using idempotent APIs and reconciliation jobs to check status with the bank.",
                "keywords": ["idempotent", "reconciliation", "timeout"],
            },
            {
                "text": "Explain Sharding in the context of user transaction history.",
                "answer": "Partitioning the database by user_id to distribute load across multiple servers.",
                "keywords": ["sharding", "partitioning", "load"],
            },
            {
                "text": "How do you design a system for instant cashback rewards?",
                "answer": "Using an event-driven architecture where a payment success event triggers a rewards service.",
                "keywords": ["event-driven", "cashback", "service"],
            },
            {
                "text": "What is the purpose of 'Chaos Engineering'?",
                "answer": "Testing system resilience by intentionally introducing failures in a controlled way.",
                "keywords": ["chaos engineering", "resilience", "testing"],
            },
            {
                "text": "How do you handle millions of concurrent users during a sale?",
                "answer": "Auto-scaling infrastructure, aggressive caching, and using CDNs.",
                "keywords": ["scaling", "caching", "concurrent"],
            },
            {
                "text": "Explain the role of Kafka in data pipelines.",
                "answer": "Acts as a high-throughput distributed messaging system for real-time data streaming.",
                "keywords": ["kafka", "streaming", "pipeline"],
            },
            {
                "text": "How do you ensure 99.99% uptime (High Availability)?",
                "answer": "Multi-region deployments, health checks, and automated recovery procedures.",
                "keywords": ["uptime", "availability", "multi-region"],
            },
            {
                "text": "What is the difference between vertical and horizontal scaling?",
                "answer": "Vertical is adding more power to a single server; Horizontal is adding more servers.",
                "keywords": ["scaling", "vertical", "horizontal"],
            },
            {
                "text": "Explain 'Service Discovery' in microservices.",
                "answer": "A way for services to find and communicate with each other automatically (e.g., using Consul).",
                "keywords": ["service discovery", "consul", "networking"],
            },
            {
                "text": "How do you handle cross-site scripting (XSS) attacks?",
                "answer": "Sanitizing user inputs and using Content Security Policies (CSP).",
                "keywords": ["xss", "sanitization", "csp"],
            },
            {
                "text": "What is 'Polyglot Persistence'?",
                "answer": "Using different databases for different data needs (e.g., SQL for transactions, NoSQL for logs).",
                "keywords": ["polyglot", "database", "persistence"],
            },
            {
                "text": "How do you optimize mobile app performance for slow networks?",
                "answer": "Reducing image sizes, using efficient protocols like gRPC, and local caching.",
                "keywords": ["mobile", "optimization", "grpc"],
            },
            {
                "text": "What is the use of 'Circuit Breakers' in API calls?",
                "answer": "To stop calling a failing service to prevent a cascade of failures.",
                "keywords": ["circuit breaker", "api", "resilience"],
            },
            {
                "text": "Explain the concept of 'Server-Side Rendering' (SSR).",
                "answer": "Rendering web pages on the server instead of the client for better SEO and speed.",
                "keywords": ["ssr", "rendering", "seo"],
            },
            {
                "text": "How do you handle database deadlocks?",
                "answer": "By acquiring locks in a consistent order and keeping transactions short.",
                "keywords": ["deadlock", "database", "lock"],
            },
            {
                "text": "What is the importance of 'Code Reviews'?",
                "answer": "Improving code quality, catching bugs early, and sharing knowledge among the team.",
                "keywords": ["code review", "quality", "bugs"],
            },
            {
                "text": "Explain the 'Open-Closed Principle' in OOPS.",
                "answer": "Software entities should be open for extension but closed for modification.",
                "keywords": ["solid", "open-closed", "oops"],
            },
            {
                "text": "How do you handle massive spikes in notification requests?",
                "answer": "Using a distributed task queue (like Celery) to process them asynchronously.",
                "keywords": ["celery", "notifications", "queue"],
            },
            {
                "text": "What is the benefit of using 'TypeScript' over JavaScript?",
                "answer": "Static typing helps catch errors during development rather than at runtime.",
                "keywords": ["typescript", "static typing", "javascript"],
            },
        ],
    }
    return render_template("company_questions.html", companies=companies)


@app.route("/domain")
def domain():
    domain_data = {
        "Hardware": [
            {
                "q": "Difference between RAM and ROM?",
                "a": "RAM is volatile memory for temporary storage, while ROM is non-volatile for permanent storage.",
                "keywords": ["volatile", "temporary", "non-volatile"],
            },
            {
                "q": "What is CPU Cache?",
                "a": "High-speed memory used by the CPU to reduce access time from main memory.",
                "keywords": ["L1/L2/L3", "speed", "latency"],
            },
            {
                "q": "What is a Motherboard?",
                "a": "The main printed circuit board that connects all components of a computer.",
                "keywords": ["pcb", "bus", "socket"],
            },
            {
                "q": "Role of GPU?",
                "a": "Specialized processor for accelerating graphics rendering and parallel processing.",
                "keywords": ["graphics", "parallel", "cores"],
            },
            {
                "q": "What is Overclocking?",
                "a": "Increasing the clock rate of a component to exceed the manufacturer's certified speed.",
                "keywords": ["clock rate", "heat", "performance"],
            },
            {
                "q": "What is a BIOS chip?",
                "a": "Firmware that initializes hardware during the booting process.",
                "keywords": ["boot", "initialization", "post"],
            },
            {
                "q": "Difference between HDD and SSD?",
                "a": "HDD uses magnetic platters; SSD uses flash memory and is much faster.",
                "keywords": ["flash", "magnetic", "speed"],
            },
            {
                "q": "What is a Transistor?",
                "a": "A semiconductor device used to switch or amplify electronic signals.",
                "keywords": ["switch", "binary", "logic"],
            },
            {
                "q": "What is CMOS?",
                "a": "A battery-powered chip that stores BIOS settings like date and time.",
                "keywords": ["battery", "settings", "time"],
            },
            {
                "q": "Purpose of PSU?",
                "a": "Converts AC from the wall outlet to low-voltage DC for computer components.",
                "keywords": ["voltage", "power", "dc"],
            },
            {
                "q": "What is thermal paste?",
                "a": "A substance used to improve heat transfer between a CPU and its heatsink.",
                "keywords": ["heat", "cooling", "conduction"],
            },
            {
                "q": "What is an Expansion Slot?",
                "a": "A port on the motherboard to add components like sound or network cards.",
                "keywords": ["pci", "expansion", "cards"],
            },
            {
                "q": "What is Northbridge/Southbridge?",
                "a": "Chipsets that manage communication between CPU, RAM, and peripherals.",
                "keywords": ["chipset", "bus", "bridge"],
            },
            {
                "q": "What is Bus width?",
                "a": "The number of bits that can be sent to the CPU simultaneously.",
                "keywords": ["bits", "parallel", "transfer"],
            },
            {
                "q": "Role of an Optical Drive?",
                "a": "Uses laser light to read/write data from CDs or DVDs.",
                "keywords": ["laser", "cd", "dvd"],
            },
            {
                "q": "What is Peripheral device?",
                "a": "An auxiliary device used to put information into or get information out of the computer.",
                "keywords": ["input", "output", "external"],
            },
            {
                "q": "What is Form Factor?",
                "a": "The physical size and shape of hardware like motherboards (e.g., ATX).",
                "keywords": ["size", "shape", "atx"],
            },
            {
                "q": "What is a Sound Card?",
                "a": "Facilitates the input and output of audio signals under control of computer programs.",
                "keywords": ["audio", "analog", "digital"],
            },
            {
                "q": "Difference between 32-bit and 64-bit?",
                "a": "Relates to the amount of data the CPU can process and the RAM it can address.",
                "keywords": ["architecture", "ram", "addressing"],
            },
            {
                "q": "What is Port (Hardware)?",
                "a": "A physical interface between a computer and other devices (e.g., USB, HDMI).",
                "keywords": ["usb", "hdmi", "interface"],
            },
        ],
        "Software": [
            {
                "q": "System vs Application Software?",
                "a": "System software runs the hardware; Application software performs specific tasks for users.",
                "keywords": ["os", "user-tasks", "drivers"],
            },
            {
                "q": "What is an Open Source Software?",
                "a": "Software with source code that anyone can inspect, modify, and enhance.",
                "keywords": ["source-code", "free", "community"],
            },
            {
                "q": "What is a Driver?",
                "a": "A program that controls a particular type of device attached to a computer.",
                "keywords": ["hardware-control", "os-bridge", "updates"],
            },
            {
                "q": "What is Malware?",
                "a": "Malicious software designed to damage or gain unauthorized access to a computer system.",
                "keywords": ["virus", "security", "threat"],
            },
            {
                "q": "Difference between Freeware and Shareware?",
                "a": "Freeware is free forever; Shareware is free for a trial period.",
                "keywords": ["trial", "cost", "license"],
            },
            {
                "q": "What is a Software Patch?",
                "a": "A quick repair job for a piece of programming to fix a bug or security hole.",
                "keywords": ["update", "bug-fix", "security"],
            },
            {
                "q": "What is an API?",
                "a": "Application Programming Interface—rules that allow two applications to talk to each other.",
                "keywords": ["integration", "communication", "web"],
            },
            {
                "q": "What is Middleware?",
                "a": "Software that provides common services to applications outside of what the OS provides.",
                "keywords": ["bridge", "services", "data"],
            },
            {
                "q": "What is Software Bloat?",
                "a": "Successive versions of software that require more memory and processing power.",
                "keywords": ["heavy", "performance", "unnecessary"],
            },
            {
                "q": "What is Version Control?",
                "a": "Management of changes to documents or programs (e.g., Git).",
                "keywords": ["git", "history", "tracking"],
            },
            {
                "q": "What is an IDE?",
                "a": "Integrated Development Environment—software for building applications (e.g., VS Code).",
                "keywords": ["coding", "tools", "debugger"],
            },
            {
                "q": "What is GUI vs CLI?",
                "a": "GUI uses visual elements (icons); CLI uses text commands.",
                "keywords": ["interface", "visual", "terminal"],
            },
            {
                "q": "What is Legacy Software?",
                "a": "Old software that is still used because it meets the user's needs but is outdated.",
                "keywords": ["outdated", "maintenance", "old"],
            },
            {
                "q": "What is a Software License?",
                "a": "Legal instrument governing the use or redistribution of software.",
                "keywords": ["legal", "terms", "usage"],
            },
            {
                "q": "What is End-User License Agreement (EULA)?",
                "a": "The contract between the software developer and the user.",
                "keywords": ["contract", "agreement", "terms"],
            },
            {
                "q": "What is Proprietary Software?",
                "a": "Software owned by an individual or company with restricted usage (e.g., Windows).",
                "keywords": ["closed-source", "paid", "restricted"],
            },
            {
                "q": "What is Backend vs Frontend?",
                "a": "Frontend is what the user sees; Backend is the server-side logic and database.",
                "keywords": ["ui", "server", "logic"],
            },
            {
                "q": "What is a Software Framework?",
                "a": "A platform for developing software applications with pre-written code.",
                "keywords": ["structure", "library", "reusable"],
            },
            {
                "q": "What is Compatibility?",
                "a": "The ability of software to run on different hardware or operating systems.",
                "keywords": ["support", "os", "hardware"],
            },
            {
                "q": "What is Software Localization?",
                "a": "Adapting a software product to a specific linguistic and cultural region.",
                "keywords": ["language", "culture", "translation"],
            },
        ],
        "Firmware": [
            {
                "q": "What is Firmware?",
                "a": "Software permanently programmed into a hardware device like a keyboard or router.",
                "keywords": ["low-level", "permanent", "embedded"],
            },
            {
                "q": "Difference between Software and Firmware?",
                "a": "Software is for users and OS; Firmware is for hardware control.",
                "keywords": ["control", "hardware", "os"],
            },
            {
                "q": "What is Flashing?",
                "a": "The process of updating firmware on a device.",
                "keywords": ["update", "risk", "rom"],
            },
            {
                "q": "What is UEFI?",
                "a": "A modern replacement for BIOS that supports larger disks and faster boot times.",
                "keywords": ["modern", "secure-boot", "gpt"],
            },
            {
                "q": "Role of Firmware in a Microwave?",
                "a": "Controls the timer, power levels, and the display panel.",
                "keywords": ["embedded", "appliance", "control"],
            },
            {
                "q": "Is Firmware stored in RAM?",
                "a": "No, it is stored in non-volatile memory like ROM or Flash memory.",
                "keywords": ["non-volatile", "rom", "storage"],
            },
            {
                "q": "Can Firmware be deleted?",
                "a": "Normally no, but it can be overwritten during an update.",
                "keywords": ["permanent", "update", "overwrite"],
            },
            {
                "q": "What happens if a firmware update fails?",
                "a": "The device may become 'bricked' and unusable.",
                "keywords": ["bricking", "failure", "corruption"],
            },
            {
                "q": "Firmware in SSDs?",
                "a": "Manages data storage, wear leveling, and communication with the computer.",
                "keywords": ["ssd", "wear-leveling", "data"],
            },
            {
                "q": "What is Embedded System?",
                "a": "A combination of hardware and firmware designed for a specific function.",
                "keywords": ["iot", "specific", "dedicated"],
            },
            {
                "q": "What is RTOS?",
                "a": "Real-Time Operating System—used in firmware for time-critical tasks.",
                "keywords": ["real-time", "timing", "critical"],
            },
            {
                "q": "Firmware in Networking?",
                "a": "Handles routing protocols and security on devices like routers.",
                "keywords": ["router", "protocols", "network"],
            },
            {
                "q": "What is a Bootloader?",
                "a": "A small program that loads the main firmware or OS after power-up.",
                "keywords": ["boot", "load", "startup"],
            },
            {
                "q": "Difference between Firmware and BIOS?",
                "a": "BIOS is a specific type of firmware for PC motherboards.",
                "keywords": ["pc", "motherboard", "bios"],
            },
            {
                "q": "Why update firmware?",
                "a": "To fix bugs, add features, or improve hardware performance.",
                "keywords": ["bug-fix", "performance", "features"],
            },
            {
                "q": "What is Secure Boot?",
                "a": "A firmware feature that ensures only trusted software is loaded during boot.",
                "keywords": ["security", "trust", "uefi"],
            },
            {
                "q": "Is Firmware OS-dependent?",
                "a": "Usually no, it interacts directly with the hardware.",
                "keywords": ["hardware-level", "independent", "low-level"],
            },
            {
                "q": "What is a Chipset Firmware?",
                "a": "Code that manages data flow between CPU and external devices.",
                "keywords": ["chipset", "flow", "data"],
            },
            {
                "q": "What is EEPROM?",
                "a": "Memory where firmware is often stored because it can be erased electronically.",
                "keywords": ["erasable", "programmable", "rom"],
            },
            {
                "q": "Firmware in Cameras?",
                "a": "Controls the sensor, image processing, and lens autofocus.",
                "keywords": ["image", "sensor", "processing"],
            },
        ],
        "Networking Components": [
            {
                "q": "Router vs Switch?",
                "a": "Router connects networks; Switch connects devices in one network.",
                "keywords": ["lan", "wan", "routing"],
            },
            {
                "q": "What is a Modem?",
                "a": "Modulator-Demodulator—converts digital data to analog for transmission over lines.",
                "keywords": ["analog", "digital", "internet"],
            },
            {
                "q": "What is an Access Point (AP)?",
                "a": "A device that creates a wireless local area network (WLAN).",
                "keywords": ["wifi", "wireless", "lan"],
            },
            {
                "q": "What is a Firewall?",
                "a": "A security system that monitors and controls incoming and outgoing network traffic.",
                "keywords": ["security", "traffic", "filter"],
            },
            {
                "q": "What is a Network Bridge?",
                "a": "Connects two different network segments together as a single network.",
                "keywords": ["bridge", "segments", "connect"],
            },
            {
                "q": "What is a Gateway?",
                "a": "A node that acts as an entrance to another network.",
                "keywords": ["entrance", "ip", "external"],
            },
            {
                "q": "What is an Ethernet Cable?",
                "a": "The most common wired connection for local area networks.",
                "keywords": ["lan", "wired", "rj45"],
            },
            {
                "q": "What is a NIC?",
                "a": "Network Interface Card—hardware that allows a computer to connect to a network.",
                "keywords": ["mac-address", "connection", "card"],
            },
            {
                "q": "What is a Hub?",
                "a": "A simple device that broadcasts data to all connected ports.",
                "keywords": ["broadcast", "unintelligent", "ports"],
            },
            {
                "q": "What is a Repeater?",
                "a": "A device that receives a signal and retransmits it to cover longer distances.",
                "keywords": ["signal", "range", "boost"],
            },
            {
                "q": "What is a Patch Panel?",
                "a": "A static board that organizes and connects network cables.",
                "keywords": ["organization", "cables", "rack"],
            },
            {
                "q": "What is PoE?",
                "a": "Power over Ethernet—sending electrical power and data over one cable.",
                "keywords": ["power", "ethernet", "cctv"],
            },
            {
                "q": "What is a VPN?",
                "a": "Virtual Private Network—creates a secure, encrypted tunnel over the internet.",
                "keywords": ["privacy", "tunnel", "encryption"],
            },
            {
                "q": "What is a Load Balancer?",
                "a": "Distributes network traffic across multiple servers to prevent overload.",
                "keywords": ["traffic", "servers", "scaling"],
            },
            {
                "q": "What is a Proxy Server?",
                "keywords": ["gateway", "privacy", "cache"],
                "a": "An intermediary between a user's device and the internet.",
            },
            {
                "q": "What is a DNS Server?",
                "a": "Translates domain names (google.com) into IP addresses.",
                "keywords": ["ip-lookup", "domain", "translation"],
            },
            {
                "q": "What is a MAC Address?",
                "a": "A unique physical address assigned to every NIC.",
                "keywords": ["physical", "unique", "address"],
            },
            {
                "q": "What is an IP Address?",
                "a": "A logical address used to identify devices on a network.",
                "keywords": ["ipv4", "ipv6", "logical"],
            },
            {
                "q": "What is SSID?",
                "a": "Service Set Identifier—the name of a wireless network.",
                "keywords": ["wifi-name", "wireless", "id"],
            },
            {
                "q": "What is a Fiber Optic Cable?",
                "a": "Cables that use light pulses to transmit data at very high speeds.",
                "keywords": ["light", "speed", "backbone"],
            },
        ],
        "Operating System Concepts": [
            {
                "q": "What is a Deadlock?",
                "a": "A situation where processes are stuck waiting for resources held by each other.",
                "keywords": ["resource", "waiting", "cycle"],
            },
            {
                "q": "What is a Kernel?",
                "a": "The core part of an OS that manages hardware and system resources.",
                "keywords": ["core", "resource-manager", "os"],
            },
            {
                "q": "Process vs Thread?",
                "a": "A process is an executing program; a thread is a smaller unit of a process.",
                "keywords": ["multitasking", "memory", "lightweight"],
            },
            {
                "q": "What is Virtual Memory?",
                "a": "A technique that uses hard drive space to mimic extra RAM.",
                "keywords": ["paging", "ram", "swapping"],
            },
            {
                "q": "What is Paging?",
                "a": "A memory management scheme that stores and retrieves data from secondary storage in blocks.",
                "keywords": ["pages", "frames", "memory"],
            },
            {
                "q": "What is a System Call?",
                "a": "A way for programs to interact with the OS kernel.",
                "keywords": ["api", "kernel", "requests"],
            },
            {
                "q": "What is File System?",
                "a": "Method of storing and organizing files on a storage device.",
                "keywords": ["ntfs", "fat32", "organization"],
            },
            {
                "q": "What is Context Switching?",
                "a": "Saving the state of a process so it can be resumed later.",
                "keywords": ["cpu", "scheduling", "state"],
            },
            {
                "q": "What is GUI?",
                "a": "Graphical User Interface—uses windows, icons, and menus.",
                "keywords": ["visual", "user-friendly", "icons"],
            },
            {
                "q": "What is Multitasking?",
                "a": "Executing multiple tasks at the same time by switching the CPU rapidly.",
                "keywords": ["cpu", "parallel", "tasks"],
            },
            {
                "q": "What is Throttling?",
                "a": "Slowing down the CPU to reduce heat or save power.",
                "keywords": ["heat", "speed", "power"],
            },
            {
                "q": "What is Booting?",
                "a": "The process of starting or restarting a computer.",
                "keywords": ["startup", "bios", "os-load"],
            },
            {
                "q": "What is Spooling?",
                "a": "Storing data temporarily so a device can process it at its own speed (e.g., printing).",
                "keywords": ["printer", "buffer", "queue"],
            },
            {
                "q": "What is Fragmentation?",
                "a": "When file parts are scattered across a disk, slowing down access.",
                "keywords": ["disk", "defrag", "speed"],
            },
            {
                "q": "What is a Semaphore?",
                "a": "A variable used to solve critical section problems in concurrent processes.",
                "keywords": ["sync", "locking", "threads"],
            },
            {
                "q": "What is BIOS?",
                "a": "Basic Input/Output System—initializes hardware during boot.",
                "keywords": ["boot", "hardware", "firmware"],
            },
            {
                "q": "What is Dual Booting?",
                "a": "Installing two operating systems on one computer.",
                "keywords": ["windows", "linux", "partitions"],
            },
            {
                "q": "What is a Shell?",
                "a": "A user interface for access to an operating system's services.",
                "keywords": ["bash", "terminal", "command-line"],
            },
            {
                "q": "What is a Device Driver?",
                "a": "Software that allows the OS to communicate with hardware.",
                "keywords": ["hardware", "communication", "software"],
            },
            {
                "q": "What is Real-time OS?",
                "a": "An OS intended for applications with fixed time constraints.",
                "keywords": ["critical", "timing", "embedded"],
            },
        ],
        "Databases": [
            {
                "q": "What is ACID?",
                "a": "Atomicity, Consistency, Isolation, and Durability—ensuring reliable transactions.",
                "keywords": ["reliability", "transactions", "integrity"],
            },
            {
                "q": "SQL vs NoSQL?",
                "a": "SQL is relational (tables); NoSQL is non-relational (document/key-value).",
                "keywords": ["schema", "scaling", "relational"],
            },
            {
                "q": "What is Normalization?",
                "a": "Organizing data to reduce redundancy and improve integrity.",
                "keywords": ["redundancy", "1nf/2nf/3nf", "structure"],
            },
            {
                "q": "What is Primary Key?",
                "a": "A unique identifier for each record in a table.",
                "keywords": ["unique", "not-null", "id"],
            },
            {
                "q": "What is Foreign Key?",
                "a": "A field that links two tables together.",
                "keywords": ["relationship", "link", "table"],
            },
            {
                "q": "What is a Database Schema?",
                "a": "The skeleton structure that represents the logical view of the database.",
                "keywords": ["structure", "design", "logic"],
            },
            {
                "q": "What is an Index?",
                "a": "A structure used to speed up data retrieval.",
                "keywords": ["speed", "search", "b-tree"],
            },
            {
                "q": "What is a DBMS?",
                "a": "Database Management System—software to manage databases.",
                "keywords": ["mysql", "oracle", "software"],
            },
            {
                "q": "What is a Transaction?",
                "a": "A single unit of work that performs operations on a database.",
                "keywords": ["commit", "rollback", "work"],
            },
            {
                "q": "What is a View?",
                "a": "A virtual table based on a result-set of an SQL query.",
                "keywords": ["virtual", "security", "query"],
            },
            {
                "q": "What is a Stored Procedure?",
                "a": "Prepared SQL code that you can save and reuse.",
                "keywords": ["reusable", "code", "server"],
            },
            {
                "q": "What is a Trigger?",
                "a": "A procedure that automatically executes when an event happens.",
                "keywords": ["automatic", "event", "insert/update"],
            },
            {
                "q": "What is a Join?",
                "a": "Combining rows from two or more tables based on a related column.",
                "keywords": ["inner", "left", "right"],
            },
            {
                "q": "What is Data Redundancy?",
                "a": "Repetition of data in a database, which can lead to errors.",
                "keywords": ["duplicate", "waste", "normalization"],
            },
            {
                "q": "What is Data Integrity?",
                "a": "The accuracy and consistency of data over its lifecycle.",
                "keywords": ["accuracy", "consistency", "quality"],
            },
            {
                "q": "What is Big Data?",
                "a": "Extremely large data sets that require special processing.",
                "keywords": ["volume", "velocity", "variety"],
            },
            {
                "q": "What is Data Mining?",
                "a": "Process of discovering patterns in large data sets.",
                "keywords": ["patterns", "analysis", "insights"],
            },
            {
                "q": "What is Data Warehouse?",
                "a": "A system used for reporting and data analysis.",
                "keywords": ["reporting", "historical", "analysis"],
            },
            {
                "q": "What is Deadlock in DBMS?",
                "a": "Two transactions waiting for each other to release locks.",
                "keywords": ["locking", "waiting", "conflict"],
            },
            {
                "q": "What is Replication?",
                "a": "Copying data from one database to another for consistency.",
                "keywords": ["copy", "availability", "backup"],
            },
        ],
        "Cloud & Virtualization": [
            {
                "q": "What is Hypervisor?",
                "a": "Software that creates and runs virtual machines.",
                "keywords": ["vm", "hardware", "host"],
            },
            {
                "q": "IaaS vs PaaS vs SaaS?",
                "a": "IaaS (Infrastructure), PaaS (Platform), SaaS (Software) are cloud service models.",
                "keywords": ["aws", "azure", "google-cloud"],
            },
            {
                "q": "What is Public Cloud?",
                "a": "Services offered over the public internet and shared across organizations.",
                "keywords": ["shared", "internet", "cost-effective"],
            },
            {
                "q": "What is Private Cloud?",
                "a": "Cloud infrastructure operated solely for a single organization.",
                "keywords": ["secure", "dedicated", "on-premise"],
            },
            {
                "q": "What is Hybrid Cloud?",
                "a": "A mix of public and private cloud environments.",
                "keywords": ["mix", "flexibility", "scaling"],
            },
            {
                "q": "What is a Virtual Machine (VM)?",
                "a": "A software-based computer that runs an OS like a physical one.",
                "keywords": ["software", "guest-os", "isolation"],
            },
            {
                "q": "What is Snapshot in Virtualization?",
                "a": "A copy of the state of a virtual machine at a specific point in time.",
                "keywords": ["backup", "state", "restore"],
            },
            {
                "q": "What is Cloud Storage?",
                "a": "Storing data on remote servers accessed via the internet.",
                "keywords": ["s3", "drive", "remote"],
            },
            {
                "q": "What is Serverless Computing?",
                "a": "Running code without managing the underlying server (e.g., AWS Lambda).",
                "keywords": ["lambda", "function", "scaling"],
            },
            {
                "q": "What is Elasticity?",
                "a": "The ability to scale cloud resources up or down automatically.",
                "keywords": ["scaling", "demand", "auto-scaling"],
            },
            {
                "q": "What is Virtual Desktop Infrastructure (VDI)?",
                "a": "Hosting desktop environments on a central server.",
                "keywords": ["remote-work", "desktop", "server"],
            },
            {
                "q": "What is a Container?",
                "a": "A lightweight way to package an application with its dependencies.",
                "keywords": ["docker", "kubernetes", "portable"],
            },
            {
                "q": "What is Multi-tenancy?",
                "a": "Architecture where a single instance of software serves multiple customers.",
                "keywords": ["shared", "cost", "isolation"],
            },
            {
                "q": "What is Edge Computing?",
                "a": "Processing data closer to where it is generated rather than in the cloud.",
                "keywords": ["latency", "iot", "proximity"],
            },
            {
                "q": "What is Cloud Migration?",
                "a": "The process of moving data and apps to the cloud.",
                "keywords": ["strategy", "moving", "adoption"],
            },
            {
                "q": "What is Disaster Recovery in Cloud?",
                "a": "Plan for restoring data and apps after a failure.",
                "keywords": ["backup", "restore", "uptime"],
            },
            {
                "q": "What is Latency in Cloud?",
                "a": "The delay before a transfer of data begins following an instruction.",
                "keywords": ["speed", "delay", "distance"],
            },
            {
                "q": "What is AWS?",
                "a": "Amazon Web Services—the world's most comprehensive cloud platform.",
                "keywords": ["amazon", "cloud", "leader"],
            },
            {
                "q": "What is Azure?",
                "a": "Microsoft’s cloud computing platform.",
                "keywords": ["microsoft", "enterprise", "cloud"],
            },
            {
                "q": "What is Google Cloud (GCP)?",
                "a": "Google’s suite of cloud computing services.",
                "keywords": ["google", "data", "ml"],
            },
        ],
        "Cyber Security Basics": [
            {
                "q": "What is Phishing?",
                "a": "Trick users into revealing data like passwords via fake emails.",
                "keywords": ["fake", "email", "scam"],
            },
            {
                "q": "Encryption vs Hashing?",
                "a": "Encryption is two-way (reversible); Hashing is one-way.",
                "keywords": ["security", "privacy", "data"],
            },
            {
                "q": "What is a Firewall?",
                "a": "A security barrier between a trusted and untrusted network.",
                "keywords": ["traffic", "filter", "protection"],
            },
            {
                "q": "What is 2FA?",
                "a": "Two-Factor Authentication—requiring two forms of ID to login.",
                "keywords": ["otp", "password", "security"],
            },
            {
                "q": "What is Ransomware?",
                "a": "Malware that locks your files and demands payment.",
                "keywords": ["scam", "crypto", "attack"],
            },
            {
                "q": "What is a VPN?",
                "a": "Virtual Private Network—hides your IP and encrypts your traffic.",
                "keywords": ["privacy", "tunnel", "internet"],
            },
            {
                "q": "What is Social Engineering?",
                "a": "Manipulating people into giving away confidential information.",
                "keywords": ["human-error", "manipulation", "scam"],
            },
            {
                "q": "What is SQL Injection?",
                "a": "An attack where malicious SQL code is inserted into a query.",
                "keywords": ["database", "hack", "input"],
            },
            {
                "q": "What is a DDoS attack?",
                "a": "Flooding a server with traffic to crash it.",
                "keywords": ["traffic", "crash", "overload"],
            },
            {
                "q": "What is an Antivirus?",
                "a": "Software used to prevent, detect, and remove malware.",
                "keywords": ["scan", "protect", "clean"],
            },
            {
                "q": "What is a Brute Force attack?",
                "a": "Trying every possible password combination until one works.",
                "keywords": ["password", "guess", "cracking"],
            },
            {
                "q": "What is a Zero-day vulnerability?",
                "a": "A flaw known to hackers before the developer has a fix.",
                "keywords": ["exploit", "patch", "unknown"],
            },
            {
                "q": "What is Biometrics?",
                "a": "Using physical traits (fingerprint, face) for authentication.",
                "keywords": ["fingerprint", "faceid", "identity"],
            },
            {
                "q": "What is a Trojan Horse?",
                "a": "Malicious software disguised as a legitimate program.",
                "keywords": ["disguise", "virus", "trap"],
            },
            {
                "q": "What is Spyware?",
                "a": "Software that secretly records your activity.",
                "keywords": ["spy", "record", "privacy"],
            },
            {
                "q": "What is an Incident Response Plan?",
                "a": "A set of instructions to help IT detect and recover from attacks.",
                "keywords": ["plan", "recovery", "it"],
            },
            {
                "q": "What is Penetration Testing?",
                "a": "Ethical hacking to find security holes in a system.",
                "keywords": ["audit", "hack", "security"],
            },
            {
                "q": "What is Cryptography?",
                "a": "The science of securing information using codes.",
                "keywords": ["math", "secret", "data"],
            },
            {
                "q": "What is a Security Patch?",
                "a": "An update to fix a security hole in software.",
                "keywords": ["fix", "update", "hole"],
            },
            {
                "q": "What is a Botnet?",
                "a": "A network of hijacked computers controlled by a hacker.",
                "keywords": ["zombie", "network", "remote"],
            },
        ],
        "Programming Basics": [
            {
                "q": "Compiler vs Interpreter?",
                "a": "Compiler translates all at once; Interpreter translates line-by-line.",
                "keywords": ["whole", "line", "speed"],
            },
            {
                "q": "What is an Algorithm?",
                "a": "A step-by-step procedure to solve a problem.",
                "keywords": ["logic", "steps", "code"],
            },
            {
                "q": "What is a Variable?",
                "a": "A container for storing data values.",
                "keywords": ["memory", "data", "storage"],
            },
            {
                "q": "What is a Function?",
                "a": "A block of code designed to perform a particular task.",
                "keywords": ["reusable", "block", "call"],
            },
            {
                "q": "What is an Array?",
                "a": "A collection of items stored at contiguous memory locations.",
                "keywords": ["list", "index", "memory"],
            },
            {
                "q": "What is a Loop?",
                "a": "A sequence of instructions that is repeated until a condition is met.",
                "keywords": ["for", "while", "repeat"],
            },
            {
                "q": "What is Recursion?",
                "a": "A function that calls itself.",
                "keywords": ["base-case", "stack", "logic"],
            },
            {
                "q": "What is a Data Type?",
                "a": "Classification of data (e.g., Integer, String, Boolean).",
                "keywords": ["int", "string", "bool"],
            },
            {
                "q": "What is Debugging?",
                "a": "The process of finding and fixing errors in code.",
                "keywords": ["bugs", "errors", "fix"],
            },
            {
                "q": "What is a Comment?",
                "a": "Text in code that is ignored by the compiler/interpreter.",
                "keywords": ["notes", "docs", "readable"],
            },
            {
                "q": "What is Syntax?",
                "a": "The set of rules that defines a correctly structured program.",
                "keywords": ["grammar", "rules", "structure"],
            },
            {
                "q": "What is Object-Oriented Programming (OOP)?",
                "a": "A paradigm based on the concept of 'objects'.",
                "keywords": ["class", "object", "pillars"],
            },
            {
                "q": "What is a Class?",
                "a": "A blueprint for creating objects.",
                "keywords": ["template", "blueprint", "oop"],
            },
            {
                "q": "What is an Object?",
                "a": "An instance of a class.",
                "keywords": ["instance", "real-world", "data"],
            },
            {
                "q": "What is Inheritance?",
                "a": "A mechanism where one class acquires properties of another.",
                "keywords": ["reuse", "parent", "child"],
            },
            {
                "q": "What is Polymorphism?",
                "a": "The ability of a function to take on multiple forms.",
                "keywords": ["flexibility", "overloading", "overriding"],
            },
            {
                "q": "What is Encapsulation?",
                "a": "Bundling data and methods that work on that data within one unit.",
                "keywords": ["private", "hiding", "security"],
            },
            {
                "q": "What is an IDE?",
                "a": "Software that provides tools for software development.",
                "keywords": ["vs-code", "tools", "coding"],
            },
            {
                "q": "What is a Library?",
                "a": "A collection of pre-written code used by developers.",
                "keywords": ["module", "import", "package"],
            },
            {
                "q": "What is a Boolean?",
                "a": "A data type that can only be True or False.",
                "keywords": ["true", "false", "binary"],
            },
        ],
        "SDLC & Engineering": [
            {
                "q": "What is Agile?",
                "a": "An iterative approach to software development focused on feedback.",
                "keywords": ["sprints", "feedback", "fast"],
            },
            {
                "q": "What is Waterfall Model?",
                "a": "A linear, sequential approach to software development.",
                "keywords": ["linear", "stages", "rigid"],
            },
            {
                "q": "What is SDLC?",
                "a": "Software Development Life Cycle—a process for building software.",
                "keywords": ["planning", "design", "testing"],
            },
            {
                "q": "What is a Sprint?",
                "a": "A set period of time during which specific work must be completed.",
                "keywords": ["agile", "time-box", "task"],
            },
            {
                "q": "What is Unit Testing?",
                "a": "Testing individual parts of code to ensure they work correctly.",
                "keywords": ["code", "isolated", "test"],
            },
            {
                "q": "What is QA?",
                "a": "Quality Assurance—ensuring the software meets quality standards.",
                "keywords": ["testing", "quality", "bugs"],
            },
            {
                "q": "What is DevOps?",
                "a": "A set of practices that combines development and operations.",
                "keywords": ["automation", "ci/cd", "deployment"],
            },
            {
                "q": "What is CI/CD?",
                "a": "Continuous Integration and Continuous Delivery.",
                "keywords": ["auto", "pipeline", "code"],
            },
            {
                "q": "What is Requirement Analysis?",
                "a": "Gathering and understanding what the software needs to do.",
                "keywords": ["needs", "client", "specs"],
            },
            {
                "q": "What is a Bug?",
                "a": "An error in a program that prevents it from working as intended.",
                "keywords": ["error", "defect", "fix"],
            },
            {
                "q": "What is Deployment?",
                "a": "The process of making software available for use.",
                "keywords": ["release", "server", "live"],
            },
            {
                "q": "What is Maintenance?",
                "a": "Updating software after release to fix bugs or add features.",
                "keywords": ["support", "update", "after-care"],
            },
            {
                "q": "What is a Prototype?",
                "a": "An early sample or model of a product to test a concept.",
                "keywords": ["model", "test", "early"],
            },
            {
                "q": "What is Scalability?",
                "a": "The ability of a system to handle a growing amount of work.",
                "keywords": ["growth", "load", "performance"],
            },
            {
                "q": "What is User Acceptance Testing (UAT)?",
                "a": "Final testing by the actual user to see if it meets their needs.",
                "keywords": ["client", "final", "test"],
            },
            {
                "q": "What is Versioning?",
                "a": "Assigning unique version names to different states of software.",
                "keywords": ["v1.0", "updates", "tracking"],
            },
            {
                "q": "What is Documentation?",
                "a": "Written text that explains how the software works.",
                "keywords": ["readme", "guide", "help"],
            },
            {
                "q": "What is a Repository?",
                "a": "A central location where code is stored and managed.",
                "keywords": ["github", "storage", "git"],
            },
            {
                "q": "What is Code Review?",
                "a": "Systematic examination of computer source code.",
                "keywords": ["check", "quality", "peer"],
            },
            {
                "q": "What is an MVP?",
                "a": "Minimum Viable Product—a version with just enough features for early users.",
                "keywords": ["basics", "startup", "first-release"],
            },
        ],
    }

    return render_template("domain.html", domains=domain_data)


@app.route("/coding")
def coding():
    # Inga 'id' dhaan HTML dropdown-oda value-ku pogum
    langs = [
        {"id": "python", "name": "Python"},
        {"id": "java", "name": "Java"},
        {"id": "c", "name": "C"},
        {"id": "c++", "name": "C++"},
        {"id": "c#", "name": "C#"},
        {"id": "javascript", "name": "JavaScript"},
    ]
    return render_template("coding.html", languages=langs)


JUDGE0_URL = "https://ce.judge0.com/submissions?wait=true"


@app.route("/run_code", methods=["POST"])
def run_code():
    data = request.json
    code = data.get("code", "")
    language = data.get("language", "").lower().strip()

    lang_map = {
        "python": 71,  # Python 3
        "java": 62,  # Java 13
        "javascript": 63,  # Node.js
        "c": 50,  # C (GCC 9.2.0) - Ippo idhu add aiyiduchu
        "c++": 76,  # C++ (GCC 14.1.0)
        "cpp": 76,  # Alias for C++
        "c#": 51,  # C# (Mono)
        "csharp": 51,  # Alias for C#
    }
    if language not in lang_map:
        return jsonify({"output": f"Language '{language}' not supported."})

    payload = {"source_code": code, "language_id": lang_map[language], "stdin": ""}

    try:
        # Step 1: Request sending
        response = requests.post(JUDGE0_URL, json=payload, timeout=20)

        if response.status_code == 201 or response.status_code == 200:
            res_data = response.json()

            # Step 2: Extracting Output (Base64 encoding prachanai illama edukkum)
            stdout = res_data.get("stdout", "")
            stderr = res_data.get("stderr", "")
            compile_output = res_data.get("compile_output", "")
            message = res_data.get("message", "")

            if stdout:
                final_output = stdout
            elif stderr:
                final_output = stderr
            elif compile_output:
                final_output = compile_output
            elif message:
                final_output = message
            else:
                final_output = "Code executed successfully (No output)."

            return jsonify({"output": final_output})
        else:
            return jsonify(
                {
                    "output": f"API Error: {response.status_code} - Unable to reach execution engine."
                }
            )

    except Exception as e:
        # Ippo indha error varudhanu paarunga
        return jsonify({"output": f"Connection Error: {str(e)}"})


interview_questions = [
    "Tell me about yourself?",
    "Why should we hire you?",
    "What are your strengths and weaknesses?",
    "Why do you want to work for this company?",
    "How do you handle pressure?",
    "Describe a difficult situation and how you overcame it.",
    "What is your greatest achievement?",
    "Where do you see yourself in 5 years?",
    "What do you know about our company?",
    "Do you have any questions for us?",
    "Explain the difference between RAM and ROM.",
    "What is an Operating System?",
    "What are ACID properties in DBMS?",
    "Explain Virtual Memory.",
    "What is a Class and Object in OOPs?",
]


@app.route("/mock_interview")
def mock_interview():
    # Oru test-ku 5 random questions mattum edukkum
    selected_questions = random.sample(interview_questions, 5)
    return render_template("mock_interview.html", questions=selected_questions)


@app.route("/hr")
def hr():
    hr_questions = [
        {
            "q": "Tell me about yourself?",
            "a": "Focus on your background, key achievements, and why you are here. Use the Past-Present-Future model.",
        },
        {
            "q": "Why should we hire you?",
            "a": "Align your skills with the company's job description. Show how you can solve their specific problems.",
        },
        {
            "q": "What are your strengths and weaknesses?",
            "a": "Share strengths relevant to the job. For weaknesses, pick a real one but explain how you are working to improve it.",
        },
        {
            "q": "Where do you see yourself in 5 years?",
            "a": "Show ambition but keep it realistic. Talk about growing within the company and mastering your current role.",
        },
        {
            "q": "Why do you want to work for this company?",
            "a": "Research the company's values, recent projects, or culture. Show that you've done your homework.",
        },
        {
            "q": "How do you handle pressure or stressful situations?",
            "a": "Give an example of a time you stayed calm. Mention tools like task prioritization or deep breathing.",
        },
        {
            "q": "What is your greatest professional achievement?",
            "a": "Use the STAR method (Situation, Task, Action, Result) to describe a specific success story.",
        },
        {
            "q": "Describe a time you had a conflict with a coworker.",
            "a": "Don't blame others. Focus on how you communicated professionally to find a resolution.",
        },
        {
            "q": "What are your salary expectations?",
            "a": "Give a range based on market research, or say you are open to negotiation based on the total package.",
        },
        {
            "q": "Do you have any questions for us?",
            "a": "Always ask! Ask about the team culture, day-to-day tasks, or the company's biggest challenges.",
        },
    ]
    return render_template("hr.html", questions=hr_questions)


TEMPLATES = [
    {"id": "modern", "name": "Modern Professional"},
    {"id": "minimal", "name": "Minimalist"},
    {"id": "creative", "name": "Creative Bold"},
    {"id": "executive", "name": "Executive Elite"},
    {"id": "tech", "name": "Tech Focus"},
    {"id": "classic", "name": "Classic Times"},
    {"id": "compact", "name": "Compact One-Page"},
    {"id": "startup", "name": "Startup Vibe"},
    {"id": "academic", "name": "Academic CV"},
    {"id": "gradient", "name": "Modern Gradient"},
]


@app.route("/resume_builder")
def resume_builder():
    # Inga dhaan unga image_d11390.png kaattura template list varudhu
    return render_template("resume_builder.html", templates=TEMPLATES)


@app.route("/generate_resume", methods=["POST"])
def generate_resume():
    full_name = request.form.get("full_name")
    experience = request.form.get("experience")
    template_id = request.form.get("selected_template")

    # Inga neenga PDF generation logic ezhudhanum
    # Simple-aa ippo oru text file-aa download panna vakkuraen
    resume_content = (
        f"Name: {full_name}\nExperience: {experience}\nTemplate Style: {template_id}"
    )

    return send_file(
        io.BytesIO(resume_content.encode()),
        as_attachment=True,
        download_name=f"{full_name}_Resume.txt",
        mimetype="text/plain",
    )


@app.route("/resume_analyzer", methods=["GET", "POST"])
def resume_analyzer():
    score = None
    if request.method == "POST":
        text = request.form["resume_text"]
        score = len(text) % 100
    return render_template("resume_analyzer.html", score=score)


notes_db = []


@app.route("/notes")
def notes():
    return render_template("notes.html", notes=notes_db)


@app.route("/courses")
def courses():
    return render_template("courses.html")


@app.route("/save_note", methods=["POST"])
def save_note():
    note_text = request.form.get("note")
    note_id = request.form.get("note_id")  # Edit panna id varum

    if note_text:
        if note_id:  # ID irundha adhu existing note-ah Edit panradhu
            idx = int(note_id)
            if idx < len(notes_db):
                notes_db[idx]["text"] = note_text
        else:  # ID illai na puthu note
            notes_db.append({"id": len(notes_db), "text": note_text})

    return redirect(url_for("notes"))


@app.route("/delete_note/<int:note_id>")
def delete_note(note_id):
    global notes_db
    # ID match aagura note-ah remove pannuvom
    notes_db = [n for n in notes_db if n["id"] != note_id]
    # ID-galai re-order pannuvom (optional)
    for i, n in enumerate(notes_db):
        n["id"] = i
    return redirect(url_for("notes"))


favorites_db = []


@app.route("/favorites")
def favorites():
    return render_template("favorites.html", favorites=favorites_db)


@app.route("/add_favorite", methods=["POST"])
def add_favorite():
    fav_text = request.form.get("fav_text")
    fav_id = request.form.get("fav_id")  # Edit panna hidden ID

    if fav_text:
        # Edit Logic
        if fav_id and fav_id.isdigit():
            idx = int(fav_id)
            for f in favorites_db:
                if f["id"] == idx:
                    f["text"] = fav_text
                    break
        # New Entry Logic
        else:
            new_id = (
                len(favorites_db) + 1
                if not favorites_db
                else favorites_db[-1]["id"] + 1
            )
            favorites_db.append({"id": new_id, "text": fav_text})

    return redirect(url_for("favorites"))


@app.route("/delete_favorite/<int:fav_id>")
def delete_favorite(fav_id):
    global favorites_db
    # Filter panni delete pannuvom
    favorites_db = [f for f in favorites_db if f["id"] != fav_id]
    return redirect(url_for("favorites"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)
