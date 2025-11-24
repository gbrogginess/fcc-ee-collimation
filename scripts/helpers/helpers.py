import numpy as np

def add_bounding_apertures(name, idx, aperture, aper_dict, idx_aper):
    idx_aper.append(idx-1)
    aper_dict[name + '_aper_entry'] = aperture.copy()
    idx_aper.append(idx)
    aper_dict[name + '_aper_exit'] = aperture.copy()

def install_apertures(line, idx_aper, aper_dict):
    shift = 0
    for idx, (aper_name, aper) in zip(idx_aper, aper_dict.items()):
        adjusted_idx = idx + shift  # Adjust index to account for prior insertions
        line.insert_element(at=adjusted_idx + 1, name=aper_name, element=aper)
        shift += 1  # Each insertion shifts future indices by 1

def install_sr_masks(line, tab, pattern, aper, prefix, at_pos):
    for ii, nn in enumerate(tab.rows[pattern].name, start=1):
        line.insert(
            f'{prefix}.{ii}.b1',
            aper.copy(),
            at=at_pos,
            from_=nn
        )

def aperture_profile(line):
    tab = line.get_table()

    aper_x, aper_y = [], []
    for nn, ee in zip(tab.name, tab.element_type):
        if ee == 'LimitEllipse':
            aper_x.append(line[nn].a)
            aper_y.append(line[nn].b)
        elif ee == 'LimitRect':
            aper_x.append(line[nn].max_x)
            aper_y.append(line[nn].max_y)
        
    aper_x = np.array(aper_x)
    aper_y = np.array(aper_y)

    return aper_x, aper_y