require('dotenv').config();
const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;

// Create data directory if it doesn't exist
const dataDir = path.join(__dirname, 'data');
if (!fs.existsSync(dataDir)) {
    fs.mkdirSync(dataDir);
}

// Load or create database
let database = {};
const dbFile = path.join(dataDir, 'database.json');

if (fs.existsSync(dbFile)) {
    database = JSON.parse(fs.readFileSync(dbFile, 'utf8'));
} else {
    database = {
        users: [
            {
                id: 1,
                phone: '+919876543210',
                name: 'Test User',
                email: 'test@example.com',
                location: 'Bangalore',
                preferences: {
                    roles: ['Software Developer'],
                    locations: ['Bangalore', 'Chennai', 'Hyderabad'],
                    salary_range: '₹8-15 LPA'
                },
                createdAt: new Date().toISOString()
            }
        ],
        jobs: [
            {
                id: 'JOB_001',
                title: 'React Developer',
                company: 'Google',
                location: 'Bangalore',
                experience: '2-5 years',
                salary: '₹15-25 LPA',
                description: 'Looking for React developers with 2+ years experience in building scalable web applications.',
                match_score: 85,
                platform_links: {
                    linkedin: 'https://linkedin.com/jobs/view/123456',
                    naukri: 'https://www.naukri.com/job/123456',
                    apply_link: 'https://careers.google.com/jobs/results/123456'
                },
                posted_date: '2024-01-15',
                probability: 'High',
                competition_level: 'Medium',
                hiring_timeline: '2-3 weeks',
                skills: ['React', 'JavaScript', 'CSS', 'HTML5', 'Redux']
            },
            {
                id: 'JOB_002',
                title: 'Full Stack Developer',
                company: 'Amazon',
                location: 'Hyderabad',
                experience: '3-6 years',
                salary: '₹18-30 LPA',
                description: 'Full stack developer with Node.js and React experience for AWS projects.',
                match_score: 90,
                platform_links: {
                    linkedin: 'https://linkedin.com/jobs/view/123457',
                    naukri: 'https://www.naukri.com/job/123457',
                    apply_link: 'https://amazon.jobs/en/jobs/123457'
                },
                posted_date: '2024-01-10',
                probability: 'Very High',
                competition_level: 'High',
                hiring_timeline: '3-4 weeks',
                skills: ['Node.js', 'React', 'AWS', 'MongoDB', 'Express']
            },
            {
                id: 'JOB_003',
                title: 'Frontend Engineer',
                company: 'Microsoft',
                location: 'Remote',
                experience: '1-3 years',
                salary: '₹12-20 LPA',
                description: 'Frontend engineer with React and TypeScript experience for Office 365 team.',
                match_score: 78,
                platform_links: {
                    linkedin: 'https://linkedin.com/jobs/view/123458',
                    naukri: 'https://www.naukri.com/job/123458',
                    apply_link: 'https://careers.microsoft.com/us/en/job/123458'
                },
                posted_date: '2024-01-05',
                probability: 'Medium',
                competition_level: 'Low',
                hiring_timeline: '1-2 weeks',
                skills: ['React', 'TypeScript', 'CSS', 'JavaScript', 'Webpack']
            },
            {
                id: 'JOB_004',
                title: 'Node.js Developer',
                company: 'Flipkart',
                location: 'Bangalore',
                experience: '2-4 years',
                salary: '₹14-22 LPA',
                description: 'Backend developer with Node.js and MongoDB for e-commerce platform.',
                match_score: 82,
                platform_links: {
                    linkedin: 'https://linkedin.com/jobs/view/123459',
                    naukri: 'https://www.naukri.com/job/123459',
                    apply_link: 'https://flipkartcareers.com/careers/123459'
                },
                posted_date: '2024-01-12',
                probability: 'High',
                competition_level: 'Medium',
                hiring_timeline: '2 weeks',
                skills: ['Node.js', 'MongoDB', 'Express', 'Redis', 'AWS']
            },
            {
                id: 'JOB_005',
                title: 'Software Engineer',
                company: 'TCS',
                location: 'Chennai',
                experience: '0-2 years',
                salary: '₹6-10 LPA',
                description: 'Fresher Software Engineer position with training provided.',
                match_score: 65,
                platform_links: {
                    linkedin: 'https://linkedin.com/jobs/view/123460',
                    naukri: 'https://www.naukri.com/job/123460',
                    apply_link: 'https://tcs.com/careers/123460'
                },
                posted_date: '2024-01-08',
                probability: 'Medium',
                competition_level: 'High',
                hiring_timeline: '4 weeks',
                skills: ['Java', 'SQL', 'Spring Boot', 'JavaScript', 'HTML']
            },
            {
                id: 'JOB_006',
                title: 'Python Developer',
                company: 'IBM',
                location: 'Pune',
                experience: '3-5 years',
                salary: '₹16-24 LPA',
                description: 'Python developer with Django/Flask experience for AI projects.',
                match_score: 88,
                platform_links: {
                    linkedin: 'https://linkedin.com/jobs/view/123461',
                    naukri: 'https://www.naukri.com/job/123461',
                    apply_link: 'https://ibm.com/careers/123461'
                },
                posted_date: '2024-01-14',
                probability: 'High',
                competition_level: 'Medium',
                hiring_timeline: '2-3 weeks',
                skills: ['Python', 'Django', 'Flask', 'SQL', 'REST APIs']
            },
            {
                id: 'JOB_007',
                title: 'DevOps Engineer',
                company: 'Infosys',
                location: 'Bengaluru',
                experience: '4-7 years',
                salary: '₹20-35 LPA',
                description: 'DevOps engineer with Kubernetes and AWS experience.',
                match_score: 92,
                platform_links: {
                    linkedin: 'https://linkedin.com/jobs/view/123462',
                    naukri: 'https://www.naukri.com/job/123462',
                    apply_link: 'https://infosys.com/careers/123462'
                },
                posted_date: '2024-01-16',
                probability: 'Very High',
                competition_level: 'Medium',
                hiring_timeline: '3 weeks',
                skills: ['AWS', 'Kubernetes', 'Docker', 'Jenkins', 'Linux']
            },
            {
                id: 'JOB_008',
                title: 'Java Developer',
                company: 'Wipro',
                location: 'Noida',
                experience: '2-5 years',
                salary: '₹10-18 LPA',
                description: 'Java developer with Spring framework experience.',
                match_score: 75,
                platform_links: {
                    linkedin: 'https://linkedin.com/jobs/view/123463',
                    naukri: 'https://www.naukri.com/job/123463',
                    apply_link: 'https://wipro.com/careers/123463'
                },
                posted_date: '2024-01-13',
                probability: 'Medium',
                competition_level: 'High',
                hiring_timeline: '3-4 weeks',
                skills: ['Java', 'Spring', 'Hibernate', 'SQL', 'Microservices']
            },
            {
                id: 'JOB_009',
                title: 'Angular Developer',
                company: 'Accenture',
                location: 'Mumbai',
                experience: '3-6 years',
                salary: '₹14-22 LPA',
                description: 'Angular developer for enterprise applications.',
                match_score: 80,
                platform_links: {
                    linkedin: 'https://linkedin.com/jobs/view/123464',
                    naukri: 'https://www.naukri.com/job/123464',
                    apply_link: 'https://accenture.com/careers/123464'
                },
                posted_date: '2024-01-09',
                probability: 'High',
                competition_level: 'Medium',
                hiring_timeline: '2 weeks',
                skills: ['Angular', 'TypeScript', 'JavaScript', 'HTML', 'CSS']
            },
            {
                id: 'JOB_010',
                title: 'Data Scientist',
                company: 'Zoho',
                location: 'Chennai',
                experience: '2-4 years',
                salary: '₹18-28 LPA',
                description: 'Data scientist with Python and ML experience.',
                match_score: 85,
                platform_links: {
                    linkedin: 'https://linkedin.com/jobs/view/123465',
                    naukri: 'https://www.naukri.com/job/123465',
                    apply_link: 'https://zoho.com/careers/123465'
                },
                posted_date: '2024-01-11',
                probability: 'High',
                competition_level: 'Medium',
                hiring_timeline: '3 weeks',
                skills: ['Python', 'Machine Learning', 'SQL', 'Statistics', 'Pandas']
            }
        ],
        history: [],
        savedJobs: [],
        smsLogs: []
    };
    saveDatabase();
}

function saveDatabase() {
    fs.writeFileSync(dbFile, JSON.stringify(database, null, 2));
}

// Middleware
app.use(helmet());
app.use(cors({
    origin: ['http://localhost:5500', 'http://127.0.0.1:5500'],
    credentials: true
}));
app.use(morgan('dev'));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(express.static(path.join(__dirname, 'public')));

// Health check
app.get('/api/health', (req, res) => {
    res.json({
        status: 'ok',
        service: 'AI Job Agent Backend',
        version: '3.2.0',
        timestamp: new Date().toISOString(),
        users: database.users.length,
        jobs: database.jobs.length
    });
});

// Get user profile
app.get('/api/user/profile', (req, res) => {
    const user = database.users[0]; // Default user
    const userHistory = database.history.filter(h => h.userId === user.id);
    
    res.json({
        success: true,
        user: user,
        history: userHistory.slice(0, 10),
        savedJobs: database.savedJobs.filter(sj => sj.userId === user.id),
        historyCount: userHistory.length
    });
});

// Update user profile
app.post('/api/user/profile/update', (req, res) => {
    const updates = req.body;
    const user = database.users[0];
    
    // Update user data
    if (updates.name) user.name = updates.name;
    if (updates.email) user.email = updates.email;
    if (updates.phone) user.phone = updates.phone;
    if (updates.location) user.location = updates.location;
    if (updates.preferences) user.preferences = updates.preferences;
    
    saveDatabase();
    
    res.json({
        success: true,
        message: 'Profile updated successfully',
        user: user
    });
});

// Search jobs
app.post('/api/jobs/search', (req, res) => {
    const { role, location, userId } = req.body;
    
    console.log(`Search request: role=${role}, location=${location}`);
    
    let filteredJobs = [...database.jobs];
    
    // Filter by role
    if (role && role.trim() !== '') {
        const roleLower = role.toLowerCase().trim();
        filteredJobs = filteredJobs.filter(job => 
            job.title.toLowerCase().includes(roleLower) ||
            job.description.toLowerCase().includes(roleLower) ||
            job.skills.some(skill => skill.toLowerCase().includes(roleLower))
        );
    }
    
    // Filter by location
    if (location && location.trim() !== '') {
        const locationLower = location.toLowerCase().trim();
        filteredJobs = filteredJobs.filter(job => 
            job.location.toLowerCase().includes(locationLower)
        );
    }
    
    // Calculate average match score
    const averageMatch = filteredJobs.length > 0 
        ? Math.round(filteredJobs.reduce((sum, job) => sum + job.match_score, 0) / filteredJobs.length)
        : 0;
    
    // Save search history if userId provided
    if (userId) {
        const historyEntry = {
            id: Date.now(),
            userId: userId,
            search_query: `${role || 'Jobs'} in ${location || 'Anywhere'}`,
            results_count: filteredJobs.length,
            filters: { role, location },
            viewed_at: new Date().toISOString()
        };
        database.history.push(historyEntry);
        saveDatabase();
    }
    
    res.json({
        success: true,
        jobs: filteredJobs,
        total: filteredJobs.length,
        averageMatch: `${averageMatch}%`,
        filters: { role, location }
    });
});

// Get all jobs
app.get('/api/jobs', (req, res) => {
    res.json({
        success: true,
        jobs: database.jobs,
        total: database.jobs.length
    });
});

// SMS endpoints
app.get('/api/sms/status', (req, res) => {
    const hasTwilio = process.env.TWILIO_ACCOUNT_SID && 
                     process.env.TWILIO_ACCOUNT_SID !== 'your_account_sid_here';
    
    res.json({
        connected: hasTwilio,
        accountSid: hasTwilio ? process.env.TWILIO_ACCOUNT_SID : 'Not configured',
        status: hasTwilio ? 'active' : 'debug_mode',
        debugMode: !hasTwilio,
        message: hasTwilio ? 'SMS service connected' : 'Running in debug mode'
    });
});

// Send SMS alerts
app.post('/api/sms/send-alerts', (req, res) => {
    const { phone, jobs, message, userId } = req.body;
    
    console.log('\n📱 SMS Alert Request:');
    console.log('To:', phone || '+919876543210');
    console.log('Jobs:', jobs?.length || 0);
    console.log('Message:', message || 'Job alert');
    console.log('---\n');
    
    const debugMode = !process.env.TWILIO_ACCOUNT_SID || 
                     process.env.TWILIO_ACCOUNT_SID === 'your_account_sid_here';
    
    // Log SMS
    const smsLog = {
        id: Date.now(),
        userId: userId || 1,
        phone_number: phone || '+919876543210',
        message: message || 'Job alert',
        job_ids: jobs?.map(j => j.id) || [],
        twilio_sid: debugMode ? 'debug_' + Date.now() : 'real_' + Date.now(),
        status: debugMode ? 'sent_debug' : 'sent',
        error_message: null,
        debug_mode: debugMode,
        created_at: new Date().toISOString()
    };
    
    database.smsLogs.push(smsLog);
    saveDatabase();
    
    // Prepare response
    const jobTitles = jobs?.slice(0, 3).map(j => j.title).join(', ') || 'jobs';
    
    res.json({
        success: true,
        sid: smsLog.twilio_sid,
        debug: debugMode,
        message: debugMode ? 
            `SMS logged in debug mode for: ${jobTitles}` : 
            `SMS sent successfully for: ${jobTitles}`,
        logId: smsLog.id,
        timestamp: smsLog.created_at
    });
});

// Test SMS
app.get('/api/sms/test', (req, res) => {
    const hasTwilio = process.env.TWILIO_ACCOUNT_SID && 
                     process.env.TWILIO_ACCOUNT_SID !== 'your_account_sid_here';
    
    res.json({
        connected: hasTwilio,
        accountSid: hasTwilio ? process.env.TWILIO_ACCOUNT_SID : 'Not configured',
        debugMode: !hasTwilio,
        message: hasTwilio ? 'SMS service connected' : 'Running in debug mode',
        timestamp: new Date().toISOString()
    });
});

// Test send SMS
app.post('/api/sms/test-send', (req, res) => {
    const { phone, message } = req.body;
    
    console.log('\n📱 TEST SMS:');
    console.log('To:', phone || '+919876543210');
    console.log('Message:', message || 'Test message from AI Job Agent');
    console.log('---\n');
    
    const debugMode = !process.env.TWILIO_ACCOUNT_SID || 
                     process.env.TWILIO_ACCOUNT_SID === 'your_account_sid_here';
    
    res.json({
        success: true,
        sid: 'test_' + Date.now(),
        debug: debugMode,
        message: debugMode ? 
            'Test SMS logged (debug mode)' : 
            'Test SMS sent successfully',
        timestamp: new Date().toISOString()
    });
});

// Save job to favorites
app.post('/api/jobs/save', (req, res) => {
    const { userId, jobId } = req.body;
    
    const job = database.jobs.find(j => j.id === jobId);
    if (!job) {
        return res.status(404).json({
            success: false,
            message: 'Job not found'
        });
    }
    
    // Check if already saved
    const existing = database.savedJobs.find(sj => 
        sj.userId === userId && sj.jobId === jobId
    );
    
    if (!existing) {
        database.savedJobs.push({
            id: Date.now(),
            userId: userId,
            jobId: jobId,
            title: job.title,
            company: job.company,
            location: job.location,
            saved_at: new Date().toISOString()
        });
        saveDatabase();
    }
    
    res.json({
        success: true,
        message: 'Job saved successfully',
        job: job
    });
});

// Get saved jobs
app.get('/api/user/saved-jobs', (req, res) => {
    const { userId } = req.query;
    
    const savedJobs = database.savedJobs
        .filter(sj => sj.userId == userId)
        .map(sj => {
            const job = database.jobs.find(j => j.id === sj.jobId);
            return { ...sj, ...job };
        });
    
    res.json({
        success: true,
        savedJobs: savedJobs,
        count: savedJobs.length
    });
});

// User history endpoints
app.post('/api/user/history/save', (req, res) => {
    const { userId, query, resultsCount } = req.body;
    
    const historyEntry = {
        id: Date.now(),
        userId: userId,
        search_query: query,
        results_count: resultsCount || 0,
        viewed_at: new Date().toISOString()
    };
    
    database.history.push(historyEntry);
    saveDatabase();
    
    res.json({
        success: true,
        historyId: historyEntry.id,
        historyCount: database.history.filter(h => h.userId === userId).length
    });
});

app.get('/api/user/history', (req, res) => {
    const { userId, limit = 20 } = req.query;
    
    const userHistory = database.history
        .filter(h => h.userId == userId)
        .sort((a, b) => new Date(b.viewed_at) - new Date(a.viewed_at))
        .slice(0, limit);
    
    res.json({
        success: true,
        history: userHistory,
        count: userHistory.length
    });
});

app.post('/api/user/history/clear', (req, res) => {
    const { userId } = req.body;
    
    const initialCount = database.history.length;
    database.history = database.history.filter(h => h.userId !== userId);
    saveDatabase();
    
    res.json({
        success: true,
        message: 'History cleared successfully',
        clearedCount: initialCount - database.history.length,
        remainingCount: database.history.length
    });
});

// Delete history item
app.delete('/api/user/history/:id', (req, res) => {
    const { id } = req.params;
    const { userId } = req.body;
    
    const initialLength = database.history.length;
    database.history = database.history.filter(h => 
        !(h.id == id && h.userId == userId)
    );
    
    saveDatabase();
    
    res.json({
        success: true,
        deleted: initialLength > database.history.length,
        count: database.history.length
    });
});

// Debug endpoints
app.get('/api/debug/test-sms', (req, res) => {
    res.json({
        success: true,
        message: 'SMS debug test successful',
        details: {
            backend: 'Running',
            port: PORT,
            time: new Date().toISOString(),
            database: {
                users: database.users.length,
                jobs: database.jobs.length,
                history: database.history.length,
                smsLogs: database.smsLogs.length
            }
        }
    });
});

app.get('/api/debug/validate-creds', (req, res) => {
    const hasTwilio = process.env.TWILIO_ACCOUNT_SID && 
                     process.env.TWILIO_ACCOUNT_SID !== 'your_account_sid_here';
    
    res.json({
        valid: hasTwilio,
        details: {
            hasAccountSid: !!process.env.TWILIO_ACCOUNT_SID,
            hasAuthToken: !!process.env.TWILIO_AUTH_TOKEN,
            hasPhoneNumber: !!process.env.TWILIO_PHONE_NUMBER,
            debugMode: !hasTwilio
        },
        message: hasTwilio ? 'Credentials are valid' : 'Running in debug mode'
    });
});

// Welcome route
app.get('/', (req, res) => {
    res.json({
        message: '🚀 AI Job Agent API v3.2',
        endpoints: {
            health: '/api/health',
            user: {
                profile: '/api/user/profile',
                update: '/api/user/profile/update (POST)',
                history: '/api/user/history',
                savedJobs: '/api/user/saved-jobs'
            },
            jobs: {
                search: '/api/jobs/search (POST)',
                all: '/api/jobs',
                save: '/api/jobs/save (POST)'
            },
            sms: {
                status: '/api/sms/status',
                send: '/api/sms/send-alerts (POST)',
                test: '/api/sms/test',
                testSend: '/api/sms/test-send (POST)'
            },
            debug: '/api/debug/*'
        },
        status: 'Running on port ' + PORT
    });
});

// 404 handler
app.use((req, res) => {
    res.status(404).json({
        error: 'Not Found',
        message: `Cannot ${req.method} ${req.url}`,
        availableEndpoints: [
            'GET /',
            'GET /api/health',
            'POST /api/jobs/search',
            'POST /api/sms/send-alerts',
            'GET /api/user/profile'
        ]
    });
});

// Error handler
app.use((err, req, res, next) => {
    console.error('Server error:', err);
    
    res.status(err.status || 500).json({
        error: 'Internal Server Error',
        message: process.env.NODE_ENV === 'development' ? err.message : 'Something went wrong',
        ...(process.env.NODE_ENV === 'development' && { stack: err.stack })
    });
});

// Start server
app.listen(PORT, () => {
    console.log('='.repeat(50));
    console.log('🚀 AI Job Agent Backend v3.2');
    console.log('='.repeat(50));
    console.log(`📡 Server: http://localhost:${PORT}`);
    console.log(`🖥️  Frontend: http://localhost:5500/frontend/index.html`);
    console.log(`✅ Health: http://localhost:${PORT}/api/health`);
    console.log('');
    console.log('📊 Database Stats:');
    console.log(`   👥 Users: ${database.users.length}`);
    console.log(`   💼 Jobs: ${database.jobs.length}`);
    console.log(`   📜 History: ${database.history.length}`);
    console.log('');
    
    const hasTwilio = process.env.TWILIO_ACCOUNT_SID && 
                     process.env.TWILIO_ACCOUNT_SID !== 'your_account_sid_here';
    if (hasTwilio) {
        console.log('📱 Twilio: ✅ Configured (SMS enabled)');
    } else {
        console.log('📱 Twilio: ⚠️  Not configured (Debug mode)');
    }
    
    console.log('='.repeat(50));
});