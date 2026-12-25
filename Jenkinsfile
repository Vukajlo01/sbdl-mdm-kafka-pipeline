pipeline {
    agent any

    stages {
        stage('Build') {
            steps {
               sh 'pipenv --python python3 sync'
            }
        }
        stage('Test') {
            steps {
               sh 'pipenv run pytest'
            }
        }
        stage('Package') {
	    when{
		    anyOf{ branch "master" ; branch 'release' }
	    }
            steps {
               sh 'zip -r sbdl.zip lib'
            }
        }
	stage('Release') {
	   when{
	      branch 'release'
	   }
           steps {
              sh "scp -i ${EDGE_NODE_KEY} -o 'StrictHostKeyChecking no' -r sbdl.zip log4j.properties main.py sbdl_submit.sh conf ${EDGE_NODE_USER}@${EDGE_NODE_HOST}:${DEPLOY_DIR}/sbdl-qa"
           }
        }
	stage('Deploy') {
	   when{
	      branch 'master'
	   }
           steps {
               sh "scp -i ${EDGE_NODE_KEY} -o 'StrictHostKeyChecking no' -r sbdl.zip log4j.properties main.py sbdl_submit.sh conf ${EDGE_NODE_USER}@${EDGE_NODE_HOST}:${DEPLOY_DIR}/sbdl-prod"
           }
        }
    }
}
