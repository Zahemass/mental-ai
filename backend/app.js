const express = require('express');
const axios = require('axios');
const cors = require('cors');

const app = express();
const PORT = 5001;

app.use(cors());
app.use(express.json());

// GET request from React and forward to Flask API
app.get('/api/questions', async (req, res) => {
    try {
        const response = await axios.get('http://localhost:5000/questions');
        res.json(response.data);
    } catch (error) {
        console.error('Error fetching questions:', error);
        res.status(500).send('Server Error');
    }
});

// POST request to submit answers
app.post('/api/submit', async (req, res) => {
    try {
        const formattedData = {
            responses: Object.keys(req.body).map(questionId => ({
                id: parseInt(questionId),
                value: req.body[questionId]
            }))
        };
        console.log('Formatted data to send to Flask:', formattedData);
        const response = await axios.post('http://localhost:5000/analyze', formattedData);
        res.json(response.data);
    } catch (error) {
        console.error('Error submitting data:', error);
        res.status(500).send('Server Error');
    }
});

app.post('/api/face-recognition', async (req, res) => {
    try {
        const { image } = req.body;
        const response = await axios.post('http://localhost:5000/face-recognition', { image });
        res.json(response.data);
    } catch (error) {
        console.error('Error processing face data:', error);
        res.status(500).send('Server Error');
    }
});

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});
