from digital_twin import get_factory_snapshot

for reading in get_factory_snapshot():

    print(reading)


st.write(incidents.columns.tolist())