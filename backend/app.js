async function checkInitialize() {
  const requestData = {
      theory: "Five Factor Model",
      llm: "OpenAI gpt-3.5-turbo", 
      subpersonality: "Crazy goth artist", 
          psi_theory_slider_params: {
              "Emotional valence": 6,
              "Arousal level": 7,
              "Selection threshold": 7,
              "Resolution level": 2,
              "Goal directedness": 2,
              "Securing rate": 4
          },
          ffm_slider_params: {
              "Openness": 6,
              "Conscientiousness": 2,
              "Extraversion": 4,
              "Agreeableness": 2,
              "Neuroticism": 6
          },
          spiral_dynamics_slider_params: {
              "Survival": 4,
              "Tribalistic": 4,
              "Egocentric": 4,
              "Absolutistic": 4,
              "Multiplistic": 4,
              "Relativistic": 4,
              "Systemic": 4,
              "Holistic": 4
          }
      }
  };

  try {
      const response = await fetch('http://127.0.0.1:5000/initialize', {
          method: 'POST',
          headers: {
              'Content-Type': 'application/json'
          },
          body: JSON.stringify(requestData)
      });

      if (response.ok) {
          const result = await response.json();
          console.log("Initialization successful:", result);
      } else {
          console.error("Initialization failed with status:", response.status);
      }
  } catch (error) {
      console.error("Error during initialization:", error);
  }

checkInitialize();