import React from 'react';
import {Composition} from 'remotion';
import {Promo} from './Promo';
import sites from './sites.json';
export const Root: React.FC = () => (
  <>
    {sites.map((s) => (
      <Composition key={s.id} id={'P' + s.id.replace(/[^0-9a-z]/gi, '')} component={Promo as any}
        durationInFrames={360} fps={30} width={1080} height={1920} defaultProps={{s}} />
    ))}
  </>
);
