# Organisation de domoticz_fork

| Branche | Utilisation |
| --- | --- |
| `development` | Suivre la branche du même nom de domoticz/domoticz. |
| `personal-dev` | Intégrer les développements du fork et les mises à jour de development. |
| `feature/mqtt`, `feature/shelly`, `feature/dashboard` | Développer chaque fonctionnalité séparément à partir de personal-dev. |
| `staging` | Tester une révision candidate de personal-dev avant diffusion. |
| `stable-arm64` | Réserver les promotions aux révisions validées sur Debian ARM64. |

La branche stable-arm64 est initialisée au commit de référence a8ed2add8. Ce point de départ ne certifie aucune compatibilité matérielle.

## Parcours des modifications

1. Synchroniser development avec le dépôt officiel en avance rapide. Si les branches divergent, examiner les commits avant de poursuivre.
2. Intégrer development dans personal-dev. Pour chaque évolution, cibler personal-dev depuis la branche feature correspondante lors de la création de la pull request.
3. Promouvoir la révision retenue vers staging. Compiler, tester les API et les permissions, vérifier les thèmes et faire migrer une copie de la base de test. Consigner les résultats et le SHA.
4. Avant toute promotion vers stable-arm64, construire l’image linux/arm64, vérifier son architecture et tester sur un hôte ARM64 isolé le démarrage, MQTT, les plugins et la persistance après redémarrage. Conserver une sauvegarde et le digest de l’image précédente.

Ces étapes sont manuelles. Aucun déploiement ne découle de la création de ces branches.

## Vérification des thèmes

Depuis la racine du dépôt, après compilation, exécuter `python3 test/python/test_theme_client.py ./domoticz` avec Playwright et Chromium installés. Ce test démarre une instance temporaire et deux sessions de navigateur. Les scénarios complémentaires de `test/gherkin/themesettings.feature` nécessitent pytest-bdd et une instance de test dédiée. Le client des thèmes personnalisés est décrit dans [Theming.wiki](Theming.wiki).
