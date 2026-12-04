import styled from '@emotion/styled'
import { Image } from 'antd'
import React from 'react'

const LogoWrapper = styled.span`
    display: inline-flex;
    align-items: center;
    height: 32px;
`

interface ILogoProps {
    onClick?: (e: React.SyntheticEvent) => void
    minified?: boolean
}

// Evolve Estate identity; preserve upstream package names and interfaces.
export const Logo: React.FC<ILogoProps> = ({ onClick, minified }) => (
    <LogoWrapper onClick={onClick} className='logo'>
        <Image
            preview={false}
            src={minified ? '/evolve-icon.svg' : '/evolve-logo.svg'}
            alt='Evolve Estate'
            width={minified ? 32 : 190}
        />
    </LogoWrapper>
)
