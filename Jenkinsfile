pipeline {
    agent any

    parameters {
        string(
            name: 'FROM_CURRENCY',
            defaultValue: 'USD',
            description: 'Source currency code (e.g. USD, EUR, GBP)'
        )
        string(
            name: 'TO_CURRENCY',
            defaultValue: 'EUR',
            description: 'Target currency code (e.g. EUR, JPY, GBP)'
        )
    }

    stages {
        stage('Fetch Exchange Rate') {
            steps {
                echo "Fetching exchange rate: ${params.FROM_CURRENCY} -> ${params.TO_CURRENCY}"
                script {
                    if (isUnix()) {
                        sh "python3 fetch_rate.py ${params.FROM_CURRENCY} ${params.TO_CURRENCY}"
                    } else {
                        bat "python fetch_rate.py ${params.FROM_CURRENCY} ${params.TO_CURRENCY}"
                    }
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'exchange_rate.html', allowEmptyArchive: true
        }
        success {
            echo "Build succeeded. View result at: ${env.BUILD_URL}artifact/exchange_rate.html"
        }
        failure {
            echo 'Failed to fetch exchange rate. Check the currency codes and try again.'
        }
    }
}
