// random-logger.js
const express = require('express');
const app = express();
const port = 3002;

// Function to generate a random log
function generateRandomLog() {
  const logs = [
    '2 Launching something awesome!',
    '2 Package delivered successfully.',
    '2 Unexpected error occurred.',
    '2 Writing logs to file...',
    '2 Investigating an issue.',
    '2 Success! Everything went smoothly.',
    '2 Warning: Potential problem detected.',
    '2 Processing request...',
  ];
  const randomIndex = Math.floor(Math.random() * logs.length);
  return logs[randomIndex];
}

// Middleware to log random logs on every request
app.use((req, res, next) => {
  console.log(`[${new Date().toISOString()}] ${generateRandomLog()}`);
  next();
});

// Basic GET route
app.get('/', (req, res) => {
  res.send('Hello, this is the random logger!');
});

// Start the server
app.listen(port, () => {
  console.log(`Random Logger app listening at http://localhost:${port}`);
});
