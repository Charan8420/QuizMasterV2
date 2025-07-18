<template>
  <p>Message from backend: {{ messageFromFlask }}</p>
</template>

<script>// Inside the <script> section of a Vue component
import axios from 'axios';

export default {
  name: 'HelloWorld',
  data() {
    return {
      messageFromFlask: ''
    };
  },
  created() {
    axios.get('http://127.0.0.1:5000/api/hello')
      .then(response => {
        this.messageFromFlask = response.data.message;
      })
      .catch(error => {
        console.error("There was an error fetching data from Flask:", error);
        this.messageFromFlask = 'Failed to connect to backend.';
      });
  }
}
</script>

<!-- Add "scoped" attribute to limit CSS to this component only -->
<style scoped>
h3 {
  margin: 40px 0 0;
}
ul {
  list-style-type: none;
  padding: 0;
}
li {
  display: inline-block;
  margin: 0 10px;
}
a {
  color: #42b983;
}
</style>
