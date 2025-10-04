// random-logger.js
const express = require('express');
const app = express();
const port = 3000;

// Function to generate a random log
function generateRandomLog() {
  const logs = [
    '1 Launching something awesome!',
    '1 Package delivered successfully.',
    '1 Unexpected error occurred.',
    '1 Writing logs to file...',
    '1 Investigating an issue.',
    '1 Success! Everything went smoothly.',
    '1 Warning: Potential problem detected.',
    '1 Processing request...',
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
