# homeassistant-cervice
Home Assistant specific integration for Build Equinox CERV-ICE platform.

# CERV Integration for Home Assistant

`Cervice` is a _custom component_ for [Home Assistant](https://www.home-assistant.io/). The integration allows you to pull data for your Build Equinox supported CERV from the Build Equinox CERV-ICE web application.

It will create a 10s of sensors (refreshed every 30 seconds), a climate entity, and register several services.

## Installation
Copy the `custom_components/cervice` folder into the config folder.

## Configuration
To add a Build Equinox CERV to Home assistant, go to Settings and click "+ ADD INTEGRATION" button. From list select "CERV-ICE" and click it, in displayed window you must enter:
- Username - CERV-ICE application username
- Password - CERV-ICE application password

## License
[MIT](https://choosealicense.com/licenses/mit/)